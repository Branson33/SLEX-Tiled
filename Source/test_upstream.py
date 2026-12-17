"""Offline integration tests for the SLEX GitHub transport and ZIP gate."""
import hashlib
import http.client
import io
import json
from pathlib import Path
import ssl
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request
import zipfile

import upstream as gh
from sourcezip import REQUIRED

BASE = '1' * 40
HEAD = 'a' * 40
REPO = 'SLASHEM-Extended/SLASHEM-Extended'
API = 'https://api.github.com/repos/' + REPO
TIP = API + '/commits?sha=master&per_page=1'
ZIP = API + '/zipball/' + HEAD
LOCATION = f'https://codeload.github.com/{REPO}/legacy.zip/{HEAD}'
COMPARE = f'{API}/compare/{BASE}...{HEAD}?per_page=100&page='


def archive(comment=HEAD.encode('ascii'), extra=()):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        z.comment = comment
        for f in sorted(REQUIRED) + list(extra):
            z.writestr('SLEX-abc/' + f, 'example')
    return out.getvalue()


def commit(sha=HEAD, text='More artifacts'):
    return dict(sha=sha, commit=dict(message=text))


def comparison(entries=None, count=1):
    return dict(status='ahead', ahead_by=count, behind_by=0, total_commits=count,
                commits=[commit()] if entries is None else entries)


class Response(io.BytesIO):
    def __init__(self, data=b'', status=200, **headers):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        super().__init__(data)
        self.status = status
        self.headers = headers

    def getheader(self, key, default=None):
        return self.headers.get(key, default)


class ApiTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / 'verified.zip'
        self.log, self.calls, self.responses = [], [], []
        # Fail even if a test forgets to provide a mock response.
        m = patch.object(urllib.request.OpenerDirector, 'open', side_effect=self.stub)
        m.start()
        self.addCleanup(m.stop)

    def stub(self, request, timeout):
        self.assertEqual(timeout, gh.TIMEOUT)
        self.assertEqual(request.get_method(), 'GET')
        self.assertTrue(request.has_header('User-agent'))
        self.assertFalse(request.has_header('Authorization'))
        self.assertFalse(request.has_header('Cookie'))
        self.assertEqual(request.get_header('Accept-encoding'), 'identity')
        self.calls.append(request.full_url)
        if not self.responses:
            self.fail('Unexpected HTTP request: ' + request.full_url)
        response = self.responses.pop(0)
        if isinstance(response, BaseException):
            raise response
        return response

    def fetch(self, *responses, before=BASE):
        self.responses[:] = responses
        self.calls.clear()
        return gh.fetch(before, self.dest, self.log.append)

    def accepted(self, data):
        return self.fetch(Response([commit()]), Response(comparison()),
                          Response(status=302, Location=LOCATION), Response(data))

    def test_branch_pinned_download_and_digest(self):
        data = archive()
        response = self.accepted(data)
        self.assertEqual(self.calls, [TIP, COMPARE + '1', ZIP, LOCATION])
        self.assertEqual(response,
                         dict(revision=HEAD, before=BASE, status='ahead', total=1,
                              commits=[dict(sha=HEAD, subject='More artifacts')],
                              sha256=hashlib.sha256(data).hexdigest(),
                              url='https://github.com/' + REPO + '/commit/' + HEAD))
        self.assertEqual(self.dest.read_bytes(), data)
        self.assertEqual(len(self.log), 4)

    def test_actions_metadata_auth_is_scoped(self):
        with patch.object(gh,'CI_API_TOKEN','disposable'), patch.object(gh.urllib.request,'build_opener') as op:
            for host,path,allowed in [(gh.API,gh.HEAD,True),
                                      (gh.API,gh.PREFIX+'/releases/latest',True),
                                      (gh.API,'/repos/other/repo/tags',False),
                                      (gh.API,gh.PREFIX+'/zipball/'+HEAD,False),
                                      (gh.DOWNLOAD,'/'+REPO+'/zip/'+HEAD,False)]:
                gh._open(host,path)
                req=op.return_value.open.call_args[0][0]
                self.assertEqual(req.get_header('Authorization'),'Bearer disposable' if allowed else None)

    def test_redirected_metadata_never_followed(self):
        for dest in [LOCATION, TIP, 'https://example.org']:
            with self.subTest(destination=dest), self.assertRaisesRegex(gh.GithubError,'redirect'):
                self.fetch(Response(status=302,Location=dest))
            self.assertEqual(self.calls, [TIP])

    def test_compare_failure_is_not_an_update(self):
        for code in (403, 429, 500):
            with self.subTest(code=code), self.assertRaises(gh.GithubError):
                self.fetch(Response([commit()]), Response(status=code))
            self.assertEqual(self.calls, [TIP, COMPARE+'1'])
            self.assertFalse(self.dest.exists())

    def test_no_update(self):
        self.dest.write_bytes(b'keep')
        result = self.fetch(Response([commit(BASE)]))
        self.assertEqual((result['status'],result['commits'],result['total'],result['sha256']),
                         ('current', [], 0, ''))
        self.assertEqual(self.calls, [TIP])
        self.assertEqual(self.dest.read_bytes(), b'keep')

    def test_initial_or_imported_zip(self):
        for base in ('', None):
            with self.subTest(base=base):
                result = self.fetch(Response([commit()]), Response(archive()), before=base)
                self.assertEqual((result['status'], result['total']), ('unknown', None))
                self.assertEqual(result['commits'][0]['sha'], HEAD)
                self.assertEqual(self.calls, [TIP, ZIP])
                self.dest.unlink()
        result = self.fetch(Response([commit()]), Response(status=404), Response(archive()))
        self.assertEqual((result['status'], result['total']), ('unknown', None))

    def test_bad_base_ids_do_not_make_requests(self):
        for identity in ['..', 'a'*39, HEAD+'\n', 'F'*40, ['master'], 5]:
            with self.subTest(identity=str(identity)), self.assertRaises(ValueError):
                self.fetch(before=identity)
            self.assertFalse(self.calls)

    def test_non_forward_histories(self):
        for status, ahead in [('behind', 0), ('diverged', 4)]:
            result = self.fetch(Response([commit()]), Response(dict(
                status=status, ahead_by=ahead, behind_by=1)))
            self.assertEqual(result['status'], status)
            self.assertEqual(result['sha256'], '')
            self.assertEqual(self.calls, [TIP, COMPARE + '1'])
            self.assertFalse(self.dest.exists())

    def test_large_compare_bounded_summary_complete_archive(self):
        entries = [commit(f'{i:040x}', f'Message {i}') for i in range(1, 516)] + [commit()]
        pages = [1, 4, 5, 6]
        replies = [Response(comparison(entries[(n-1)*100:n*100],len(entries))) for n in pages]
        data = archive()
        result = self.fetch(Response([commit()]), *replies, Response(data))
        self.assertEqual(self.calls, [TIP] + [COMPARE+str(n) for n in pages] + [ZIP])
        self.assertEqual(result['total'], 516)
        self.assertEqual(len(result['commits']), 200)
        self.assertEqual(result['commits'][0]['sha'], HEAD)
        self.assertEqual(result['commits'][-1]['subject'], 'Message 317')
        self.assertEqual(self.dest.read_bytes(), data)

    def test_partial_comparison_rejected(self):
        bad = [None, [], {}, comparison(count=0), comparison(entries=[]),
               comparison(entries=[commit(BASE)]), comparison(entries=[commit('b'*40)]),
               comparison(entries=[commit(),commit()], count=2),
               dict(comparison(),status='ahead',behind_by=1), dict(comparison(),ahead_by=True)]
        for item in bad:
            with self.subTest(payload=item), self.assertRaises(ValueError):
                self.fetch(Response([commit()]), Response(item))
            self.assertFalse(self.dest.exists())

    def test_summary_text(self):
        text = '  \tA\x1b\tB\u202eC\x00D   😄\r\nsecond line'
        result = self.fetch(Response([commit(text=text)]), Response(archive()), before='')
        self.assertEqual(result['commits'][0]['subject'], 'A B C D 😄')
        self.assertEqual(len(gh._commit(commit(text='x'*1500))['subject']), 200)
        self.assertEqual(gh._commit(commit(text='\n'))['subject'], '(untitled commit)')

    def test_invalid_api_response(self):
        for data in [b'x', b'\xff', [], None, [commit(),commit()], [commit('master')],
                     [commit(HEAD+'\n')], [commit(HEAD, None)], [{}]]:
            with self.subTest(data=data), self.assertRaises((gh.GithubError,ValueError)):
                self.fetch(Response(data))
            self.assertFalse(self.dest.exists())

    def test_timeout_offline_certificate_and_disconnect(self):
        for exc, message in [(TimeoutError(), 'timed out'), (OSError('offline'), 'network'),
                             (ssl.SSLCertVerificationError(), 'certificate'),
                             (ssl.SSLError(), 'secure'), (http.client.IncompleteRead(b'no'), 'interrupted')]:
            with self.subTest(error=type(exc)), self.assertRaisesRegex(gh.GithubError, message):
                self.fetch(urllib.error.URLError(exc) if isinstance(exc,OSError) else exc)
            self.assertFalse(self.dest.exists())

    def test_http_errors_and_rate_limits(self):
        for status, extra, message in [(403, {'X-RateLimit-Remaining':'0'},'limit'),
                                       (403, {'Retry-After':'2'},'limit'),
                                       (429, {},'limit'), (403, {},'403'),
                                       (404, {},'404'), (500, {},'500'), (302, {},'redirect')]:
            with self.subTest(status=status), self.assertRaisesRegex(gh.GithubError, message):
                self.fetch(Response(b'private response', status, **extra))
        error = urllib.error.HTTPError(TIP, 404, 'url', {}, Response(status=404))
        with self.assertRaisesRegex(gh.GithubError, '404'):
            self.fetch(error)

    def test_unsafe_redirects_never_followed(self):
        for location in [None, 'https://evil.invalid', LOCATION.replace('https:', 'http:'),
                         LOCATION.replace('github.com/', 'github.com.evil.invalid/'),
                         LOCATION.replace('github.com/', 'github.com:443/'),
                         LOCATION.replace('https://', 'https://login@'),
                         LOCATION.replace('/legacy.zip/', '/../legacy.zip/'),
                         LOCATION.replace(HEAD, 'master'), LOCATION.replace(HEAD,'0'*40),
                         LOCATION.replace(REPO,'A/B'), LOCATION+'?query=1', LOCATION+'#frag',
                         LOCATION+'\r\n', LOCATION.replace('codeload','api')]:
            with self.subTest(location=location), self.assertRaisesRegex(gh.GithubError, 'redirect'):
                self.fetch(Response([commit()]), Response(status=302, Location=location), before='')
            self.assertEqual(self.calls, [TIP, ZIP])
            self.assertFalse(self.dest.exists())

    def test_no_second_redirect(self):
        with self.assertRaisesRegex(gh.GithubError, 'redirect'):
            self.fetch(Response([commit()]), Response(status=302,Location=LOCATION),
                       Response(status=302, Location=LOCATION), before='')
        self.assertEqual(self.calls, [TIP, ZIP, LOCATION])
        self.assertFalse(self.dest.exists())

    def test_urllib_redirect_handler_disabled(self):
        opener = urllib.request.build_opener(gh._NoRedirect)
        self.assertEqual([type(h) for h in opener.handlers if isinstance(h, urllib.request.HTTPRedirectHandler)],
                         [gh._NoRedirect])
        for status in (301,302,303,307,308):
            response = Response(status=status, Location='https://example.org')
            self.assertIs(opener.error('https', urllib.request.Request(TIP),response,status,
                                       'redirect',response.headers), response)
        self.assertFalse(self.calls)

    def test_verified_location_variants(self):
        data = archive()
        location = LOCATION.replace('/legacy.zip/', '/zip/')
        response = self.fetch(Response([commit()]), Response(status=302,Location=location),
                              Response(data,**{'Content-Length':str(len(data))}), before='')
        self.assertEqual(self.calls, [TIP, ZIP, location])
        self.assertEqual(response['sha256'], hashlib.sha256(data).hexdigest())

    def test_exact_comment_and_source_check(self):
        for data in [archive(b''), archive(HEAD.encode()+b'\xff'), archive(BASE.encode()),
                     archive(extra=['../outside']), b'not-zip']:
            with self.assertRaises((ValueError,zipfile.BadZipFile)):
                self.accepted(data)
            self.assertFalse(self.dest.exists())

    def test_bounded_response_sizes(self):
        with patch.object(gh,'MAX_JSON',10), self.assertRaisesRegex(ValueError, 'limit'):
            self.fetch(Response([commit()]))
        with patch.object(gh,'LIMIT',200), self.assertRaisesRegex(ValueError, 'limit'):
            self.accepted(archive())
        for key,value in [('Content-Length','huge'),('Content-Length','5'),
                          ('Content-Length',str(gh.LIMIT+1)),('Content-Encoding','gzip')]:
            with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                self.fetch(Response([commit()]), Response(archive(),**{key:value}), before='')
            self.assertFalse(self.dest.exists())

    def test_overall_timeout(self):
        with patch.object(gh.time,'monotonic',side_effect=[0, 91]), self.assertRaisesRegex(gh.GithubError,'timed out'):
            self.fetch(Response([commit()]))
        self.assertFalse(self.dest.exists())

    def test_existing_dest_never_removed(self):
        self.dest.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):
            self.fetch(Response([commit()]), before='')
        self.assertEqual(self.dest.read_bytes(), b'keep')
        self.assertEqual(self.calls, [TIP])

    def test_drop_partial_archive_on_read_failure(self):
        class Broken(Response):
            def read1(self,n):
                if self.tell():raise TimeoutError()
                return super().read1(128)
        with self.assertRaisesRegex(gh.GithubError,'timed out'):
            self.fetch(Response([commit()]),Broken(archive()),before='')
        self.assertFalse(self.dest.exists())


if __name__ == '__main__':
    unittest.main()
