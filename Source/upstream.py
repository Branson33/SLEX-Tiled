"""Read the public SLEX master branch. Uses fixed URLs and defaults to anonymous access.

A check resolves master exactly once. All subsequent requests, including
comparison pages, use the resolved commit ID. Only the source ZIP endpoint
may redirect, and then only once to this repository and revision on codeload.
This module never runs the downloaded code.
"""
import contextlib
import http.client
import io
import json
from pathlib import Path
import re
import ssl
import time
import zipfile
import urllib.error
import urllib.request

from sourcezip import LIMIT, ensure, scan

REPOSITORY = 'SLASHEM-Extended/SLASHEM-Extended'
API = 'api.github.com'
# Only the GitHub Actions controller may set this in memory. Never persisted.
CI_API_TOKEN = None
DOWNLOAD = 'codeload.github.com'
PREFIX = '/repos/' + REPOSITORY
HEAD = PREFIX + '/commits?sha=master&per_page=1'
SHA = re.compile(r'[0-9a-f]{40}')
PAGE = 100
MAX_COMMITS = 200
MAX_JSON = 24 * 1024 * 1024
TIMEOUT = 25
CHUNK = 128 * 1024


class GithubError(RuntimeError):
    """A concise failure for the launcher. Never echo HTTP bodies or URLs."""


class _Unavailable(GithubError):
    """Missing branch, archive or comparison (HTTP 404)."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    # Return the response without urllib fetching a target. _download
    # handles exactly one allowed Location and creates a fresh request.
    def http_error_302(self, req, fp, code, msg, headers):
        return fp
    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def _open(host, path):
    # Use system TLS roots and the user's standard HTTPS proxy settings.
    # Never forward an API credential to codeload or a redirected request.
    headers = {'User-Agent': 'SLEX-Tiled/1.3', 'Accept-Encoding': 'identity'}
    if host == API:
        headers.update({'Accept': 'application/vnd.github+json',
                        'X-GitHub-Api-Version': '2026-03-10'})
        if CI_API_TOKEN and path.startswith(PREFIX + '/') and not path.startswith(PREFIX + '/zipball/'):
            headers['Authorization'] = 'Bearer ' + CI_API_TOKEN
    req = urllib.request.Request(f'https://{host}{path}', headers=headers)
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        return opener, opener.open(req, timeout=TIMEOUT)
    except urllib.error.HTTPError as response:
        return opener, response
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, OSError):
            raise exc.reason from exc
        raise


@contextlib.contextmanager
def _response(host, path):
    try:
        connection, response = _open(host, path)
        with contextlib.closing(connection), contextlib.closing(response):
            yield response
    except ssl.SSLCertVerificationError as exc:
        raise GithubError('GitHub certificate verification failed. Check the clock and Ubuntu CA certificates.') from exc
    except ssl.SSLError as exc:
        raise GithubError('A secure connection to GitHub could not be established.') from exc
    except TimeoutError as exc:
        raise GithubError('GitHub timed out. Try Update again when connected.') from exc
    except (OSError, http.client.HTTPException) as exc:
        raise GithubError('GitHub connection failed or was interrupted. Check the network in Ubuntu.') from exc


def _check(response):
    code = response.status
    if code == 200:
        return
    if code == 404:
        raise _Unavailable('GitHub could not find the public SLEX repository, master branch or pinned archive (404).')
    if code == 429 or (code == 403 and (
            response.getheader('X-RateLimit-Remaining') == '0' or response.getheader('Retry-After'))):
        raise GithubError('GitHub request limit reached. Wait before retrying. Public API limits normally reset within an hour.')
    if code == 403:
        raise GithubError('GitHub refused the request (403). Check public repository access or retry after the rate limit resets.')
    if 300 <= code < 400:
        raise GithubError('GitHub returned an unexpected redirect. Check that the public SLEX project has not moved.')
    raise GithubError(f'GitHub request failed (HTTP {code}). Try again later.')


def _copy(response, output, limit, seconds):
    _check(response)
    encoding = response.getheader('Content-Encoding', 'identity')
    ensure(encoding.lower() == 'identity', 'Unsupported GitHub response encoding.')
    length = response.getheader('Content-Length')
    if length is not None:
        ensure(re.fullmatch('[0-9]{1,12}', length), 'Invalid GitHub response length.')
        length = int(length)
        ensure(0 < length <= limit, 'GitHub response is empty or exceeds the download limit.')
    count = 0
    deadline = time.monotonic() + seconds
    while True:
        # read1 returns after one buffered socket read, allowing an overall
        # response time budget even if the peer sends a trickle of bytes.
        block = response.read1(min(CHUNK, limit + 1 - count))
        if time.monotonic() > deadline:
            raise GithubError('GitHub download timed out. Check the network and try again.')
        if not block:
            break
        count += len(block)
        ensure(count <= limit, 'GitHub response exceeds the download limit.')
        try:
            output.write(block)
        except OSError as exc:
            raise GithubError('Cannot save the GitHub download. Check available disk space.') from exc
    ensure(count and (length is None or count == length), 'Incomplete GitHub download. Try again.')


def _metadata(path):
    data = io.BytesIO()
    with _response(API, path) as response:
        _copy(response, data, MAX_JSON, 90)
    try:
        return json.loads(data.getvalue().decode('utf-8'))
    except (ValueError, RecursionError) as exc:
        raise GithubError('GitHub returned an invalid response. Check for a captive network login.') from exc


def _commit(entry):
    ensure(isinstance(entry, dict) and isinstance(entry.get('sha'), str)
           and SHA.fullmatch(entry['sha']) and isinstance(entry.get('commit'), dict)
           and isinstance(entry['commit'].get('message'), str), 'Invalid GitHub commit metadata.')
    line = entry['commit']['message'][:1024].splitlines()
    # Preserve printable names, discard terminal escapes and bidi overrides.
    subject = ''.join(c if c.isprintable() else ' ' for c in (line[0] if line else ''))
    subject = ' '.join(subject.split()) or '(untitled commit)'
    return dict(sha=entry['sha'], subject=subject[:197] + '...' if len(subject) > 200 else subject)


def _compare(before, head, progress):
    prefix = f"{PREFIX}/compare/{before}...{head['sha']}?per_page={PAGE}&page="
    try:
        first = _metadata(prefix + '1')
    except _Unavailable:
        # An offline import may come from an unconnected source repository.
        return 'unknown', [head], None
    ensure(isinstance(first, dict), 'Missing GitHub comparison.')
    status, ahead, behind = (first.get(k) for k in ('status', 'ahead_by', 'behind_by'))
    ensure(all(type(n) is int and 0 <= n <= 2**31 - 1 for n in (ahead, behind)),
           'Invalid GitHub comparison counts.')
    valid = {'ahead': ahead > 0 and behind == 0, 'behind': behind > 0 and ahead == 0,
             'diverged': ahead > 0 and behind > 0}
    ensure(isinstance(status, str) and valid.get(status), 'Inconsistent GitHub history. Update stopped.')
    if status != 'ahead':
        return status, [], ahead

    # The API orders comparisons oldest first. For a long history, jump
    # to the final pages rather than exhausting the anonymous request quota.
    last = (ahead + PAGE - 1) // PAGE
    start = max(0, ahead - MAX_COMMITS)
    commits = []
    for page in range(start // PAGE + 1, last + 1):
        if page == 1:
            data = first
        else:
            progress(f'Reading GitHub commit page {page} of {last}')
            data = _metadata(prefix + str(page))
        ensure(isinstance(data, dict) and data.get('status') == status and
               data.get('ahead_by') == ahead and data.get('behind_by') == behind and
               isinstance(data.get('commits'), list) and
               len(data['commits']) == min(PAGE, ahead - (page - 1) * PAGE),
               'Incomplete GitHub comparison. Try again.')
        commits.extend(_commit(c) for c in data['commits'])
    ids = {c['sha'] for c in commits}
    ensure(len(ids) == len(commits) and before not in ids and head['sha'] in ids,
           'GitHub comparison does not match the requested revisions.')
    return status, commits[-MAX_COMMITS:][::-1], ahead


def _download(sha, out):
    with _response(API, PREFIX + '/zipball/' + sha) as response:
        if response.status != 302:
            _copy(response, out, LIMIT, 480)
            return
        location = response.getheader('Location') or ''
    # Exact ASCII allowlist covers both GitHub archive layouts. Do not
    # follow a Location with credentials, query, port, other ref or scheme.
    for kind in ('legacy.zip', 'zip'):
        path = f'/{REPOSITORY}/{kind}/{sha}'
        if location.isascii() and location.lower() == f'https://{DOWNLOAD}{path}'.lower():
            with _response(DOWNLOAD, path) as response:
                _copy(response, out, LIMIT, 480)
            return
    raise GithubError('Rejected a GitHub redirect outside the pinned public SLEX archive.')


def fetch(parent_revision, destination_path, progress=print):
    """Fetch a pinned upstream ZIP into a fresh private staging path.

    The newest 200 summaries are returned, newest first. The ZIP always
    contains the entire source tree, even if more than 200 commits changed.
    A caller should review an 'unknown' base before running a build.
    """
    before = '' if parent_revision is None else parent_revision
    ensure(isinstance(before, str) and (before == '' or SHA.fullmatch(before)),
           'Invalid installed revision. Check the selected release.')
    progress('Checking the SLEX master branch on GitHub')
    rows = _metadata(HEAD)
    ensure(isinstance(rows, list) and len(rows) == 1, 'GitHub did not return one SLEX master commit.')
    head = _commit(rows[0])
    sha = head['sha']
    url = f'https://github.com/{REPOSITORY}/commit/{sha}'
    if sha == before:
        status, commits, total = 'current', [], 0
    elif not before:
        status, commits, total = 'unknown', [head], None
    else:
        progress(f'Comparing {before[:12]} with {sha[:12]}')
        status, commits, total = _compare(before, head, progress)
    result = dict(revision=sha, before=before, status=status, commits=commits,
                  total=total, sha256='', url=url)
    if status not in ('ahead', 'unknown'):
        return result
    progress(f'Downloading the complete SLEX source for {sha[:12]}')
    dest = Path(destination_path)
    # Opening exclusively outside the cleanup handler ensures a pre-existing
    # file, including a symbolic link, is never replaced or removed.
    stream = dest.open('xb')
    try:
        with stream:
            _download(sha, stream)
        progress('Verifying the pinned commit, ZIP contents and source tree')
        with zipfile.ZipFile(dest) as archive:
            ensure(archive.comment == sha.encode('ascii'), 'GitHub source ZIP does not match the requested commit.')
        checked = scan(dest)
        ensure(checked['revision'] == sha, 'The downloaded source revision changed during inspection.')
        result['sha256'] = checked['sha256']
        return result
    except BaseException:
        dest.unlink(missing_ok=True)
        raise
