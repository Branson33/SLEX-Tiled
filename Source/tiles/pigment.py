"""Visible name colors take precedence over broad ANSI hints."""
import re
from collections import Counter
HEX="000000 00b6ff ff6c00 ff0000 0000ff 009100 6cff00 ffff00 ff00ff 914700 b64700 ffb691 476c6c ffffff dadab6 6c91b6 999999 494955 542078 9850ee fc79ae 007674 35ebca e7ab28 941b34 baf5ff".split()
SWATCH="black|sky blue|orange|red|blue|green|lime|yellow|magenta|dark brown|ochre|peach|slate background|white|ivory|steel blue|gray|charcoal|deep purple|violet|pink|teal|turquoise|gold|burgundy|ice".split('|')
ANSI=['A','D','F','J','E','I','V','Q','R','C','G','H','B','I','W','N']
names={
'A':'black jet-black ebony coal-black pitch-black jet onyx',
'B':'azure sky-blue brilliant-blue bright-blue light-blue cerulean cornflower blueish bluish',
'C':'orange tangerine orange-hued copper coppery orangered ginger apricot',
'D':'red scarlet vermillion vermilion reddish ruby cherry fiery red-hot red-eyed crimson',
'E':'blue dark-blue deep-blue sea-blue ocean-blue navy cobalt indigo lapis sapphire lapis-lazuli midnight-blue',
'F':'green dark-green forest-green olive jade emerald malachite grassy verdant greenish moss mossy',
'G':'lime bright-green light-green lime-green chartreuse neon-green',
'H':'yellow yellowish pale-yellow lemon goldenrod fluorescent-yellow',
'I':'magenta fuchsia bright-magenta',
'J':'brown brownish dark-brown coffee cacao chocolate cinnamon mahogany umber sepia charcoal-brown chestnut leather wooden wood oak walnut bamboo',
'K':'ochre ocher dark-ochre tawny russet rust rusty bronze caramel auburn tan',
'L':'peach salmon beige light-brown flesh fleshy',
'N':'white chalk-white snow-white snowy bright-white',
'O':'ivory bone cream creamy ecru linen pearl pale-grey pale-gray off-white platinum',
'P':'silver silvery quicksilver chrome steel metallic iron aluminum aluminium pewter metal tin mithril',
'Q':'grey gray greyish grayish greying graying ash ashen granite zinc stone slate',
'R':'charcoal obsidian smoky lead dark-grey dark-gray gunmetal',
'S':'purple deep-purple dark-purple royal-purple eggplant',
'T':'violet lavender lilac amethyst iris grape mauve orchid',
'U':'pink light-red rosy rose rose-colored blush pinkish cherry-blossom',
'V':'teal sea-green green-blue',
'W':'turquoise cyan bright-cyan aqua aquamarine mint',
'X':'gold golden gilded brass amber honey topaz',
'Y':'burgundy puce deep-red dark-red dark-ruby blood blood-red maroon wine claret sanguine',
'Z':'icy ice ice-cold frozen frost frosted clear glass glassy transparent colorless crystal pale-blue light-cyan'
}
# Hyphenated hues use both segments except when they specify one recognized shade.
words={w.replace('-',' '):c for c,s in names.items() for w in s.split()}
words.update({'silver':'QN','silvery':'QN','quicksilver':'QN','chrome':'QN','polished silver':'QN','silver plated':'QN','silver and black iron':'QNA','silver grey':'QN','silvermoon':'QN','meteosteel':'P','iceblock':'Z','plasteel':'P','offwhite':'O','blackened':'A','blackscreen':'A','coppered':'C','cyanism':'W','rainbow':'DCHEFT','prismatic':'DCHEFT','multihued':'DHFBT','multi hued':'DHFBT','multicolored':'DHFBT','multicolor':'DHFBT','iridescent':'WUT','colorful':'DHFB','multi colored':'DHFBT','color changing':'DUWB','color shifting':'DUWB','blood blue':'EY','green blue':'FE','blue green':'EF','light purple':'T','dull yellow':'XH','grey and red':'QD','gray and red':'QD','greenish blue':'FE','dark green':'F','sea blue':'E','yellowish brown':'JH','purple red':'SD','violet red':'TD','blood colored':'Y','white gold':'NX','dull black':'A','golden brown':'JX','pearl grey':'QN','white greying':'NQ','black pearl':'A','black glass':'A','black metal':'A','white ash':'NO','white buffalo':'N','red lacquered':'D','blue colored':'E','blue coloured':'E','light wood':'K','dark metal':'R','green steel':'FP','blue steel':'EP','dark lapis':'E','red striped':'D','dark wood':'J','black iron':'A','dark elven':'R','white handed':'N','grey shaded':'Q','gray shaded':'Q','camo':'FJK','camouflage':'FJK'})
# Do not let a generic substance or object noun dilute a specific color adjective.
weak=set('bone flesh leather wooden wood oak walnut bamboo metallic iron steel metal ash stone glass glassy crystal ice icy frozen frosted'.split())
pat=re.compile(r"(?<![a-z])("+'|'.join(re.escape(w) for w in sorted(words,key=lambda x:(-len(x),x)))+r")(?![a-z])")
def color_words(family,label):
 if family=='scroll':return []
 low=re.sub('[-_/]+',' ',label.casefold())
 low=re.sub(r"\s+",' ',low).strip()
 if family=='artifact':low=re.sub(r'\btinfoil\b','silver',low)
 if family=='food' and low in {'orange','peach','lemon','pear','melon'}:return {'orange':['C'],'peach':['L'],'lemon':['H'],'pear':['G'],'melon':['F']}[low]
 if family=='potion' and low in ('blueberry','light red','dark','milky','chocolate','berry','clear','yoghurt','tannin','black lily','pearl grey'):
  return list({'blueberry':'E','light red':'U','dark':'R','milky':'N','chocolate':'J','berry':'Y','clear':'Z','yoghurt':'O','tannin':'J','black lily':'A','pearl grey':'QN'}[low])
 # Avoid homonyms in arbitrary text and item nouns.
 low=re.sub(r'\b(tin opener|ring mail|rock and roll|stone to flesh|by the book)\b','',low)
 matches=pat.findall(low)
 strong=[m for m in matches if m not in weak]
 if strong:matches=strong
 result=list(dict.fromkeys(c for w in matches for c in words[w]))
 if not result and re.search(r'\bdark\b',low):result=['R']
 return result
material={2:'O',5:'O',6:'J',7:'J',8:'J',9:'O',11:'P',12:'P',13:'C',14:'P',15:'X',16:'O',17:'Z',19:'Z',21:'Q',24:'A',25:'O',32:'Y',33:'L',34:'R',35:'R',36:'R',37:'P',38:'O',41:'B',42:'P',45:'N',46:'Q',47:'P',48:'X',49:'X',54:'O',55:'F',56:'P',58:'K',59:'E',60:'C'}
def colors(family,label,source,mat):
 c=color_words(family,label)
 if c:return c,'label'
 # New source branches can add colors outside the original 16 slots.
 if not 0<=source<len(ANSI):return [material.get(mat,'Q')],'estimated'
 if family=='scroll':return [ANSI[source]],'seal'
 if source==8 and mat in material:return [material[mat]],'material'
 if family in ('weapon','armor','ball','chain','tool') and source==6 and mat in (11,12,17,37,42,47):return [material[mat]],'material'
 return [ANSI[source]],'source'
