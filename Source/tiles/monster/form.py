"""Body plans for the SLEX field guide, in drawing order rather than game slot order.

A class is a useful starting point, not a biological assertion. A token ending
in 'ant' might be 'giant'. A zombie can have the body plan of a bat. A bat
can be a tiny mimic. Avoid free substring matches and review obscure guesses.
Rows below are drawing suggestions for a 16-by-16 cell, not added game lore.

Columns: design name | source classes | explicit words | main masses.
Underscores in explicit words join phrases. A matching family label takes
precedence over shared plans. A detail after ~ requires a head.
"""
import re

_PLANS = """
ant|ant|ant ants memant grant|Three beads with a pinched waist and a larger rear lobe~Kink the antennae above the jaws
beetle|ant xan|beetle beetles scarab stag_beetle weevil|A high oval shell split by a straight wing seam~Notch a short snout into the front
roach|ant|cockroach roach radroach|Flatten a long shield over two tapering wing covers~Sweep hairline feelers past the front rim
bee|ant xan|bee bees bumblebee honeybee|Round fuzzy thorax, paired translucent arcs, blunt striped abdomen
wasp|ant xan|wasp hornet yellowjacket yellow_jacket|Separate the wedge-shaped abdomen from the chest by a thread
dragonfly|ant|dragonfly damselfly|Two offset pairs of long panes cross a narrow needle of a body
butterfly|ant|butterfly butterflies|Large rounded upper wings over a smaller scalloped pair
moth|ant|moth silkmoth|Fur collar above triangular wings draped like a tent
firefly|ant|firefly lightning_bug glowworm|A dark wing case opens on a round glowing tail bulb
fly|ant xan|fly flies fruitfly blowfly bloatfly housefly drone midge gnat|Two short veined wing paddles above a bent teardrop~Two large facet domes
mosquito|ant xan|mosquito horsefly bloodsucker|Tilt a needle abdomen below narrow folded wings~A straight piercing tube projects forward
termite|ant|termite|Long soft barrel with thin ring seams~Broad flat incisor block
grasshopper|ant|grasshopper cricket hopper locust|A high-backed tapered wedge under a folded zigzag flank
mantis|ant|mantis|A thin upright thorax and heavy projecting abdomen~Triangular face tipped sideways
flea|ant|flea sand_flea|A narrow crescent carapace with comb-like ridges and a deep belly
louse|ant|louse lice|Short squat shield with a tiny neck and frilled rear
larva|ant spider worm|larva grub caterpillar maggot larvae|A bent string of plump folds narrowing at the ends
migo|ant|migo mi_go|Jointed cone with paired gill fans and a bristling crown
blob|blob|blob glob blot corroblob|Asymmetric wet dome spreading into a low puddle with one trailing bead
cube|blob jelly pudding|cube gelatinous_cube|Stepped back corner, translucent square front and suspended flecks
snail|blob|snail|A tall spiral on a creeping base with a tapered rear
slug|blob|slug|A low rippled skirt rises to a blunt lip at the front
cockatrice|cockatrice|cockatrice chickatrice pyrolisk scrapotrice|A crested bird breast and a curling serpent tail~High comb over a hooked beak
chicken|cockatrice|hen chicken rooster chick cock|Plump tapering body with an upturned fan of tail feathers~Short beak and stepped comb
parrot|cockatrice bat|parrot cockatoo macaw|A tapered torso with a split trailing feather fan~Tall crest and blunt hooked bill
penguin|piercer bat cockatrice|penguin|Upright pear with a contrasting oval bib and a low rear point
hound|dog|dog hound puppy pup husky terrier dingo canine watchdog|Deep forechest, lifted flank and narrow waving tail~Long muzzle beneath folded ears
wolf|dog|wolf warg direwolf wolves|Sloping mane leads to a narrow waist and rough trailing brush~Long muzzle and sharp upright ears
jackal|dog|jackal coyote|Lean level back, pinched flank and a short tapering brush~Long alert ears and fine muzzle
fox|dog|fox vixen kitsune|Small body balanced by a large rising brush with a pale tip~Wedge face and oversized ears
hyena|dog|hyena|A raised spiky shoulder ridge slopes sharply into low hips
cerberus|dog demon|cerberus|Wide chest with three clearly separated necks and a heavy lowered tail
weasel|dog rodent|weasel ferret stoat mink|Long arched ribbon of fur with a thin dark tail
badger|dog rodent quadruped|badger wolverine|Low broad shovel front with coarse fur and a short tail~Pointed snout edged with pale stripes
raccoon|dog rodent quadruped|raccoon racoon tanooki tanuki|Low domed back and a wide ringed tail~Dark mask beneath round ears
eye|eye|eye eyes leye gaze|A thick offset iris within a floating rim, with a single bright glint
gazer|eye|beholder gazer holdgazer|A central iris, jaw crescent and several small stalks of unequal height
sphere|eye light vortex|sphere orb ball|Circular core with a broken outer halo and a small off-centre crescent
bomb|eye grue|bomb explosive mine rollmine|Round casing with a square collar, a bent fuse and a separate spark
gas spore|eye|spore gas_spore|Swollen translucent bladder rimmed with uneven pressure blisters
camera|eye|camera camera_eye eyebot|A glass lens projects from a box with a flash unit on one side
cat|feline|cat cats kitten housecat feline hellcat|Curved back with a thin upright tail and compact haunches~Triangular ears frame a flat muzzle
tiger|feline|tiger|Thick neck and low belly with deep tapering side stripes
lion|feline|lion lioness|Heavy forequarters taper to a thin tufted tail~Build a notched mane if appropriate
panther|feline|panther leopard jaguar puma cougar cheetah cheatah|Long low spine over gathered hips and a sweeping counterweight tail
lynx|feline|lynx linx bobcat serval|High rounded haunch with a clipped tail~Ear tufts and a broad cheek ruff
gremlin|gremlin|gremlin jermlaine galltrit|Squat wedge of a torso with an asymmetric back ridge~Broad flared ears and a flat grin
gargoyle|gremlin golem|gargoyle|Angular crouched mass on a chipped base with folded stone fins
humanoid|humanoid|humanoid|Broad upper trunk narrowing at the waist over a split base
halfling|humanoid human|hobbit halfling hobbitish|Short rounded torso, low belt and a small travel pack~Curl the forelock
dwarf|humanoid human|dwarf dwarven dwarvish duergar|Short square torso, layered tunic and broad belt~Heavy brow over a forked beard
mind flayer|humanoid|mind_flayer mindflayer flayer illithid|Narrow robed frame with a high ribbed collar~Long skull and separated mouth tendrils
bugbear|humanoid|bugbear|Wide rough shoulder mantle over a thick hunched trunk~Project a blunt furry snout
imp|imp|imp quasit scamp homunculus|Spindly hunched frame with an oversized hooked tail~Pointed ears and a sharp chin
lemure|imp|lemure nupperibo|An uneven fleshy mound with heavy sloping folds on a melting base
tengu|imp|tengu|Ruffled feather cape over a narrow upright body~Long projecting bill beneath a small cap
jelly|jelly|jelly gel puyo tschelli|A wobbling bell with a flat base and bright inner crescent
ooze|jelly pudding blob|ooze slime puddle|A spreading scalloped slick leaves thin threads and detached globules
kobold|kobold|kobold kobolds|Small stooped trunk with a thin balancing tail and raised shoulder~Short reptilian muzzle
kappa|kobold|kappa|Low rimmed shell across the back~Flat crown dish and small bill
leprechaun|leprechaun|leprechaun tuchechaun debtechaun|A tiny flaring coat with broad belt and dangling purse~A tall soft hat with a buckle
lemming|leprechaun rodent|lemming superlemming|Nearly round fur ball with a barely visible tail~A blunt muzzle with small round ears
mimic|mimic|mimic permamimic mimicker permamimicker|Fold the exposed body into a broad hinge around an irregular tooth seam
chest mimic|mimic|chest box luggage|Break the line of a raised lid with jagged teeth and a loop of tongue
door mimic|mimic|door|Tall panel tipped open, bent hinge on one side and a toothed jamb
book mimic|mimic|book|Two pitched covers split around a central spine with fanged pages
nymph|nymph|nymph|A tapered draped torso trails into a curled hem~A loose lock sweeps to one side
dryad|nymph|dryad wood_nymph|Bark-textured torso branching into a leaf canopy and root skirt
water spirit|nymph|naiad nixie nereid rusalka water_nymph siren|An upright crest flowing into a broad wave with one foamy spur
fairy|nymph|faerie fairy pixie sprite|Slender body with large leaf-shaped upper wings and two lower buds
orc|orc|orc orcish uruk_hai uruk urc|Thick slanting shoulders, low belly and a wide belt~Lower tusks push up from a square jaw
goblin|orc|goblin hobgoblin snotling|Smaller hunched frame with a jagged vest~Wide ears flank a long angular nose
sentai|orc|sentai|Swept shoulder chevrons over a fitted suit~Horizontal visor across a pointed helmet
piercer|piercer|piercer stalactite|A broad rock cap tapers to a long downward lance with one chipped side
drill|piercer|penetrator|A narrow inverted cone segmented by a spiral cutting groove
maul|piercer|smasher|A hanging block widens into a blunt striking face below a narrow stem
hook|piercer|ripper|Two uneven curved hooks split from a heavy stone cap
crasher|piercer|crasher|A thick faceted droplet with a split blunt point and falling chips
roper|piercer|roper|Stalagmite mound with long fishing filaments curling from its sides
quadruped|quadruped|quadruped rothe|Low horizontal barrel with raised shoulder and a narrow rump
bear|quadruped yeti zouthern|bear grizzly panda polar_bear|Bulky sloping back and a round haunch~Short round ears and a blunt broad nose
boar|quadruped|boar pig hog warthog|Low bristled ridge rising into a high neck~Flat snout with upward tusks
sheep|quadruped|sheep lamb ram ewe|A scalloped fleece mass on a narrow lower edge~Dark muzzle with small ears
goat|quadruped|goat ibex|Angular shoulders, dipped back and a short raised tail~A tapered chin tuft
bovine|quadruped snake|cow bull ox cattle buffalo bison brahmin|Square hanging chest, long flank and a small tasselled tail~Wide blunt muzzle
elephant|quadruped|elephant mammoth mastodon mumak oliphaunt|An immense domed back and a thin tail~Broad ear fan, curved tusk and curled trunk
deer|quadruped|deer stag doe gazelle antelope elk moose|Rounded haunches and a narrow rising neck~Tapered muzzle under two tall ears
anteater|quadruped|anteater|An arched back flows into a great shaggy tail~Long tubular muzzle points down
rhino|quadruped|rhino rhinoceros|Two broad plates around the rib cage~Set a heavy horn low above the snout
rodent|rodent|rodent|Compact arched body with a tapering rear and small rounded front
rat|rodent|rat rats wererat sewer_rat|Hunched spine and a long kinked hairless tail~Pointed whisker muzzle
mouse|rodent|mouse mice|Tiny pear with a thin curling thread of tail~Large circular ears
rabbit|rodent|rabbit bunny hare|High rounded haunch folded forward around a bobtail~Two long ears separated by a notch
mole|rodent|mole gopher|Low saddle of fur with a mound of soil~Short pointed nose
hedgehog|rodent|hedgehog porcupine|Serrated dome of quills sloping toward a tiny front
beaver|rodent|beaver|Short thick barrel over a large paddle tail~Two square incisor chips
squirrel|rodent|squirrel chipmunk|Upright pear backed by a curled plume wider than the chest
spider|spider|spider spiders spiderling arachnid tarantula widow recluse webmaker|Round abdomen behind a smaller front plate with a clear notch between
harvestman|spider|daddy_longlegs harvestman|Tiny oval hub hung high in a wide empty frame
scorpion|spider|scorpion scopion|Flattened oval plates beneath a jointed tail curling over the back
centipede|spider|centipede decipede crawler|Flat staggered segments zigzag diagonally, ending in paired long feelers
millipede|spider|millipede|Thick cylindrical rings curl around a small central opening
tick|spider ant|tick mite|An inflated bag with a small offset attachment point
trapper|trapper|trapper lurker|Lift the corners of a broad thin sheet around a dark folding seam
snare|trapper bad_food|snare trap|Two serrated leaf cups straddle a narrow hinge
unicorn|unicorn|unicorn|An arched neck above a rounded polished flank and a streaming tail~Straight tapering horn projects upward
horse|unicorn|horse pony stallion mare steed warhorse battlehorse pegasus pegasi kelpie|Long barrel and a curved neck edged with mane, trailing a switch tail
vortex|vortex|vortex vortices|Two offset crescents close around a dark well, with the lower arc tapering
cloud|vortex light|cloud fog gas mist vapor steam smoke|A broken bank of rounded billows with a trailing thread
portal|vortex|portal rift|Tall inclined open ring with a staggered echo at one edge
worm|worm|worm wurm|Sinuous thick tube with several raised ring seams ending in a round opening
worm mass|worm|worm_mass worms|Several thin winding bodies interlace around negative spaces
leech|worm|leech|Flattened tapered ribbon with a wide sucker disc at one end
wyrm|worm dragon|wyrm|Long scaled coil with a razor ridge and a narrow tip~Spined muzzle rises above the coil
xan|xan|xan insect bug|Needle-pointed carapace above two folded wing cases
grid bug|xan|grid_bug grid_error|Angular segmented shell with right-angle projections
software bug|xan|error windows program|Insect silhouette broken into offset square blocks with a missing corner
light|light|light|Concentric rings interrupted by short unequal rays
star|light|star|Alternating long and short tapered points around a compact white core
beam|light|beam|A broad diagonal shaft cut into staggered strips of light
laser|light|laser waser|One needle-straight shaft pierces two thin transverse rings
ray|light|ray|A tight focal point spreads out into a fan of separating rays
bulb|light|bulb|A rounded globe pinches into a short ribbed socket
boomer|light|boomer|A split flash crown surrounds a dark kernel with detached shards
wisp|light ghost|wisp|Teardrop flame with a bent tip trailing two sparks
marsupial|zouthern|mammal|Sloped chest over a deep pouch and a thick slanting tail
kangaroo|zouthern|kangaroo wallaby|High narrow chest over oversized hips and a long stiff balancing tail
platypus|zouthern|platypus egg_laying_mammal|A long low furry body with a broad paddle tail~Flat projecting duck bill
wombat|zouthern|wombat koala|A squat fur block, rounded corners and near-absent tail~Soft ears and a large blunt nose
"""
_PLANS += """
angel|angel|angel deva aleax planetar grigori|High symmetrical mantle over a bell hem with a detached halo
seraph|angel|seraph archon|Layer nested fans of feathers behind a narrow radiant core
couatl|angel|couatl|Feathered fans grow from the high bend of a coiled serpent
ki-rin|angel|ki_rin kirin|Slender equine profile with scaled flanks and a flame-like mane~Sweep a single horn back
alien|angel|alien martian selenite|Inverted teardrop upper body above a narrow stem~Smooth high forehead
bat|bat|bat bats gibat flapbat|A compact body held in the notch of two scalloped membranes~Two high triangular ears
bird|bat cockatrice|bird sparrow dove|Rounded breast and a narrow trailing wedge of feathers~Pointed bill on a short neck
raven|bat cockatrice|raven crow rook magpie|Broad feather cape tapering to a fan tail~Long wedge bill over a rough throat
owl|bat|owl|Broad upright ovoid with scalloped wing edges~Disced face and a short hooked beak
duck|bat|duck drake_duck mallard goose|Boat-shaped body, cocked tail and a rising curved neck~Widen the bill
raptor|bat|eagle hawk falcon condor vulture|Broad wings broken into finger-like tips above a small tail fan~Hook the bill tightly
phoenix|bat|phoenix firebird|A steep rising bird outline trailing three long flame-like plumes
harpy|bat|harpy garuda|A feathered torso between long tapered wings~Human brow and a swept crest
centaur|centaur|centaur|An upright torso rises from the front of a long horse barrel with a switch tail
leocentaur|centaur|leocentaur|Upright torso joins a sloping feline flank with a tufted tail
drider|centaur spider|drider sprow|A slim upright torso rooted in the front of a rounded spider abdomen
dragon|dragon|dragon dragons dragom drakken beamdragon neckdragon seraphon|Arched scaled neck rises above a ribbed breast and long hooked tail~Strong projecting jaw
drake|dragon|drake wyrmling drakeling|Low wedge trunk with short neck and a trailing sawback tail
pseudodragon|dragon|pseudodragon psuedodragon|Short pear body with a very long raised tail and a delicate crest
hydra|dragon lizard|hydra|Wide scaled back under a high spreading fan of separate necks
wyvern|dragon|wyvern|A lightly built torso bridges two sail wings and a long barbed tail
mantidragon|dragon|mantidragon|A thin upright mantis thorax over a coiled scaled dragon tail~Triangular jaws
elemental|elemental|elemental|A broken vertical mass held together by a smaller suspended core
flame|elemental|fire_elemental fire flame inferno lava magma|Alternating upward tongues enclose a dark teardrop with a split crown
wave|elemental|water_elemental water floodwave flood|A breaking crest hooks over a deep hollow and a spray of droplets
gust|elemental|air_elemental wind air storm|Three offset horizontal curls converge into one narrow funnel
crag|elemental|earth_elemental earth stone rock|Several cracked slabs form a heavy base under a floating angular crown
ice spire|elemental|ice frost blizzard|A fan of sharp prisms split by one tall diagonal shard
spark|elemental|lightning electricity plasma thunder|Branching diagonal arcs wrap a bright angular kernel
fungus|fungus|fungus fungi|Stack staggered shelf fans up a ribbed core and show a torn rim
lichen|fungus|lichen sicklichen sessilichen|Low flattened rosettes of overlapping forks with dark gaps
mold|fungus|mold mould deathmold|Soft raised cushion with a fringe of unequal pinheads
mushroom|fungus bad_food|mushroom toadstool|A broad sloped cap with a notched underside over a thick offset stem
shrieker|fungus|shrieker|A fluted bell cap opens into a dark horn on a short root
colony|fungus|colony|Separate three rounded growths joined by a thin branching web
spore|fungus bad_food|spore|A pitted round seed case split down one side with escaping dots
stalk|fungus|stalk|Tall crooked filament bearing a heavy bud over exposed fibres
growth|fungus|growth|Several unequal lobes erupt from a broken uneven crust
wort|fungus|wort|A spray of thin branching stems terminates in tear-shaped pods
patch|fungus|patch|Low island of flat fronds spreading out in broken concentric rings
force patch|fungus|force_patch|Raised angular perimeter of linked growths with a clear square void
warp patch|fungus|warp_patch|Crescent bed of filaments swept into a tilted spiral with a split tail
force fungus|fungus|force_fungus|Two broad shelf tiers meet a central crystalline rib
warp fungus|fungus|warp_fungus|A corkscrew core carries shelf fans displaced to alternating sides
fungobot|fungus|fungobot|A mushroom cap built of metal panels over a square vented motor
gnome|gnome|gnome gnomish|Compact belted cone with a round belly~Bent pointed cap and a short nose
gnoll|gnome humanoid|gnoll|A hunched fur collar and peaked back above a belted chest~Hyena muzzle
giant|giant|giant titan|Pillar-like body beneath a shoulder span almost as wide as the cell
minotaur|giant|minotaur|High bison hump over a broad upright chest~Bovine muzzle framed by a horn arc
ettin|giant|ettin|Wide uneven shoulders below two short necks~Separate two blocky faces with a notch
jabberwock|jabberwock|jabberwock carollian_monster|An angular neck loops out from a pear-shaped body with a twisted tail~Prominent incisors
constable|kop|kop policeman police officer kaptain kchief sergeant lieutenant kommissioner kriminologist detective katcher kleever keelhauler|Broad belted coat with one bright shield patch~Peaked service cap
sephirah|kop|sephirah|A faceted pendant shape with a thin broken concentric ring
lich|lich|lich arch_lich archlich|An angular high collar over a tattered narrow robe~Bone mask with a broken jaw line
demilich|lich|demilich|A floating split skull fringed with loose gem chips and no robe
mummy|mummy|mummy mummified|A tapered wrapped trunk with a loose strip unrolling from the flank
modron|mummy|modron|A geometric core with rivets and a separate raised control panel
monodrone|mummy|monodrone|A round shell with exposed gearing on one edge and a central port
naga|naga|naga mininaga|An upright scaled neck above a double loop and a pointed tail
ogre|ogre|ogre boogre|Huge pear-shaped trunk under a hunched shoulder shelf~Broad chin and tiny ears
pudding|pudding|pudding|A heavy melting mound spreads in thick fingers with a trailing drip
shoggoth|pudding|shoggoth quylthulg|An irregular fleshy mound studded with smaller globes and a gaping slit
mechanic|quantmech|mechanic engineer|Upright torso crossed by an apron strap with a hanging tool belt~Goggles over a high brow
automaton|quantmech gnome golem|automaton robot android droid clockwork protectron|Stack a box chest and a narrow waist between two exposed cog rims
generator|quantmech|generator|A cylindrical coil between block supports, linked to a bent conduit
rust beast|rustmonst|rust_monster rust_disintegrator|A low plated shell narrows to a hooked tail~Long forked corrosion feelers
disenchanter|rustmonst|disenchanter|High shoulders taper toward a narrow tail~Long downturned feeding tube
snake|snake|snake serpent garter_snake|A tapering S-curve doubles back around a narrow coil
cobra|snake|cobra|A raised neck broadens into a flattened hood above a loose coil
viper|snake|viper moccasin|A tight spring coil flings a short neck forward~Triangular snout and two pale fangs
constrictor|snake|python boa anaconda|Thick overlapping loops tighten around one dark central gap
rattlesnake|snake rustmonst|rattlesnake|A sharp S bend and a stack of beads on the raised tail tip
troll|troll|troll trolloid olog_hai|An arched back with a thin waist and a ragged hanging hide~Long chin and projecting nose
hulk|umber|hulk umber_hulk|Oversized shoulder plates around a short torso~Armoured brow over split mandibles
horror|umber|horror terror|An off-centre core with a gaping fissure beneath a ridged hump
vampire|vampire|vampire vamp|A tall forked collar flares into a folded cape~Two bright fangs below the mouth
wraith|wraith|wraith specter spectre|A pointed empty cowl dissolves into thin jagged strands
wight|wraith zombie|wight barrow_wight draugr|Broken mail forms a slumped upright torso under a burial mantle
xorn|xorn|xorn blaxorn|A rocky barrel with triangular flanges and an opening at its apex
yeti|yeti|yeti sasquatch bigfoot|A broad shaggy upper body with an uneven fringe dropping to a narrow base
ape|yeti|ape gorilla chimpanzee orangutan|High shoulder hump, heavy chest and a tucked rump~Protruding brow
monkey|yeti|monkey baboon lemur aye_aye|Small hunched torso with a curved tail rising behind~Round ears
owlbear|yeti quadruped|owlbear|A barrel of shaggy fur with feather ruff~Round owl disc and hooked beak
zruty|yeti|zruty|A shaggy upright wedge with a sloping ridge of fur
zombie|zombie|zombie corpse cadaver walker revenant undead|Sag one shoulder and break the lower contour into hanging rags
skeleton|zombie|skeleton skeletal|Open rib bars and a narrow central spine over a split pelvic girdle
skull|zombie|skull|A broad bony dome with small broken teeth under the cheek ledge
ghoul|zombie|ghoul|Low crouched trunk with a sharp rib ridge~Long open jaw below a bare brow
human|human|human man woman lady girl boy person adventurer|Upright tunic with narrow belt and an off-centre folded hem
elf|human humanoid|elf elven elvish drow|Slim tapered cloak with a narrow split shoulder mantle~Swept pointed ears
soldier|human kop|soldier trooper guard mercenary fighter warrior|Upright armoured trunk with broad straight pauldrons and a diagonal strap
caster|human|mage sorcerer wizard warlock witch|Flared robe with an angular cape and star clasp~Tall folded hood
thief|human|thief rogue bandit burglar|Close-fitting tunic, canted waist and an off-centre pouch~Low hood
knight|human|knight templar paladin|Round shoulder plates above a broad shield-like cuirass~Barred helm with short plume
cleric|human|priest priestess cleric monk|Long straight robe crossed by a bright forked stole
ghost|ghost|ghost phantom poltergeist|Hollow translucent drapery widens into a rolling scalloped tail
shadow|ghost wraith|shadow shade|A narrow upright void edged by vanishing slivers and a trailing floor stain
soul|ghost wraith|spirit soul|Suspended hollow drop with two long wispy tails
golem|golem|golem|Large block chest balanced on a smaller block, separated by a dark hinge
statue|golem gremlin mimic|statue|Motionless carved mass with flat bevels and a stepped plinth
armour|golem|armor armour|Hollow breastplate between detached shoulder plates and a flared fauld
blade|golem|blade sword knife|A diagonal cutting edge with a bright bevel and a crosswise guard
wheel|golem|wheel|A thick treaded rim surrounds a hub on thin uneven spokes
umbrella|golem|umbrella kasa_obake|A scalloped parasol with a long hooked shaft under a raised crown
doll|golem humanoid|doll puppet|A tiny buttoned body with exposed hinge circles~Oversized round stitched cap
demon|demon|demon daemon fiend dremora|High jagged shoulders narrow to a barbed tail~Sharp crown ridges
devil|demon imp|devil|A narrow angular trunk within a hooked fork of tail~Twin horns and pointed chin
horseman|demon zombie|horseman rider|A high cloaked rider overlaps a long equine flank
eel|eel|eel|A ribbon curves around an open loop under a continuous low fin
fish|eel|fish mackerel bass goby carp tuna goldfish sculpin|A compressed spindle with a split tail fan and a short upper fin
shark|eel flyfish|shark barracuda|A pointed spindle carries a tall triangular dorsal and sloping crescent tail
hammerhead|eel|hammerhead_shark|Wide transverse bow on a long tapered shark body with a high dorsal
piranha|eel flyfish|piranha pirhana|A deep disc with a small tail and prominent toothed leading edge
jellyfish|eel flyfish|jellyfish|A translucent hemispherical bell trails thin sinuous filaments
crab|eel|crab|Flat wide shield edged with side spines and a split front
whale|eel flyfish|whale|A blunt heavy bow narrows to a broad lifted fluke with a mist plume
dolphin|eel|dolphin|Smooth arched back below a curved dorsal, ending in a narrow beak
kraken|eel flyfish|kraken squid octopus hententmon|A swollen mantle over separated coiling tentacles and a dark central gap
urchin|eel|urchin|A small round shell encircled by long thin spines
lizard|lizard|lizard gecko iguana|A long low back and a tail recurved toward the shoulder~Angular short jaw
draconian|lizard dragon|draconian lizardman|An upright scaled trunk with a finned spine and balancing tail~Reptile snout
frog|lizard|frog toad bullfrog|A squat oval with puffed throat over two folded side bulges~Wide flat mouth
newt|lizard|newt salamander twen|A small smooth tube with a long paddle-shaped tail~Blunt round snout
crocodile|lizard flyfish|crocodile alligator|A stepped ridge along a low heavy back~Elongated jaws with interlocking teeth
turtle|lizard eel|turtle tortoise tortle|Deep domed carapace broken into polygon plates over a short tail
chameleon|lizard|chameleon|A ridged arch ending in a distinct spiral tail
triceratops|lizard|triceratops|Low bulky hindquarters under a broad circular neck frill~Three short projecting horns
tyrannosaur|lizard|tyrannosaurus rex|Heavy raised hips balanced by a long straight tail~Thick box jaw
living food|bad_food|food ration|An off-kilter food bundle with a torn wrapper opening into a bite
plant|bad_food trapper|plant|A thick split stem rises between paired leaves over curling roots
tree|bad_food|tree ent willow treant|Forked trunk over exposed roots with an uneven leafy crown
flower|bad_food|flower tulip rose poppy|A single broad bloom on a bent stem framed by two leaves
fern|bad_food|fern|Cut deep gaps between drooping pinnate fronds
mushroom patch|bad_food|mushroom_patch|Stagger three caps of different sizes on a shared fringe of fibres
sprout|bad_food|sprout seedling|A coiled shoot with two folded leaves and a bulb at its base
vine|bad_food|ivy vine|A climbing zigzag stem dotted with angular leaves
moss|bad_food|moss|Low springy cushion with tufts at the fringes
pie|bad_food|pie|Crimp a circular pastry shell around a peaked filling in a shallow pan
potato|bad_food kobold zouthern mummy zombie quadruped demon|potato|An off-balance tuber with pits and crooked sprouts
tomato|bad_food trapper|tomato|A ribbed sphere below a five-pointed leaf stem
coin|bad_coins|coin mascoin gakcoin|Broad tilted disc with a raised rim and an off-centre stamp
coin heap|bad_coins|coins pile_of_coins pennies dimes|A leaning stack with a loose upright disc and a dark gap
gem heap|bad_coins|gems|Several faceted points jut out of a scattered pile
figurine|bad_coins|play_figure|Tiny carved upright token fixed to an oval base
nemesis|nemese||A tall asymmetrical mantle with a single high shoulder and split hem
grue|grue|grue|A sideways crescent of darkness with a broken contour and a sharp inner notch
pixel|grue|pixel dot tile|A stepped square cell with an offset trailing block and a missing corner
wall|wallmonst|wall|Offset masonry courses, one broken top corner and a projecting stone
barricade|wallmonst|barricade|Three tilted planks lashed to a crossbar, separated by narrow gaps
barrier|wallmonst|barrier cutoff|A rippling upright sheet confined between two unequal pylons
card|wallmonst|hearts spades diamonds clubs|Tilted playing card with a large central suit mark and a turned corner
bell|wallmonst|bell|A flared bell hangs from a loop over a small clapper
rubber|rubmonst|rubber rub_monster|Thick elastic arch compressed at one side with a thin stretched loop
eraser|rubmonst|eraser|Chamfered rectangular block with crumbs near its worn end
archfiend|archfiend||An imposing upright mass within a sharply pleated tiered mantle
teacher|archfiend human|teacher principal|Squared coat with a diagonal book edge and a narrow pointer
turret|turret|turret sentry|Wide swivel base below an offset gun housing with a protruding barrel
dispenser|turret|dispenser|A squat reservoir under a narrow side nozzle and an upright pump
tower|turret|tower column monolith|Tapered plinth supporting an upright column with a projecting cornice
flying fish|flyfish|fish flying_fish jumping_fish firefish lavafish|Arched fish with long outspread pectoral fins and a forked tail
airborne eel|flyfish|eel|Long wave-shaped body rising from an upturned tail fan
trove|trove|trove|Braced cache with an uneven overflowing rim and one large contents emblem
special slot|worm_tail||Keep the original display until the slot has been checked in context
worm tail|worm_tail|long_worm_tail|One continuous curved section ending in a tapered point
"""
_PLANS += """
living shoe||shoe|Separate a curved sole from a pitched upper and hollow collar
boot||boot boots|High upright cuff above a broad projecting toe and separate heel
sandal||sandal sandals|Thin sole with two arched straps enclosing clear gaps
sneaker||sneaker sneakers|Low cut upper with a thick sole and crossed lacing
pump||pump pumps|Arched instep narrows sharply between a pointed toe and slender heel
garment||socks pants|A bent fabric tube with an open ribbed cuff
vehicle||car truck|Slanted cab rises above a low chassis with two separate wheel rims
toaster|ant|toaster|A compact rounded box with slotted top, lever and a projecting slice
cart|gnome|cart|A tilted tray over an axle with two spoked wheels
monitor|turret|monitor|A bulky screen with interrupted scan lines and a narrow stand
hand|ghost rubmonst|hand|Separate the fingers of a floating palm above a ragged cuff
serpent whirl|vortex|viportex|Curve a snake into a hollow spiral around an engulfing centre
mechanical spider|spider|spider_drone|A riveted abdomen pivots behind an oval front housing
drum spider|spider|principal_bongo|A drum-like central shell set between the spider joints
swimmer spider|spider|fishel_blubber|A spider abdomen with broad lateral fins and a notched front
shoe spider|spider|plof_anje|An arched spider body over a row of tiny sandal soles
train ant|ant|trainant|Stack three insect segments like train cars with a narrow chimney
clock ant|ant|techant|A large dial on a pinched insect body~Bend two antennae like clock hands
chocolate wisp|light|truffe_chocolate_wisp|Rounded truffle with a spiral and a trailing flame
glyph|light|scramble_glyph|Offset blocks form an irregular broken glyph
living wall|wallmonst|swallowall|Step the stone courses inward around an open dark jaw
scissor golem|golem|scissor_golem|Two metal loops on a squat block below open crossed blades
"""
_PLANS += """
needlefish|eel|needlefish snipehaha|A dart-like narrow body below a small sail fin~An elongated needle snout
swimmer|eel flyfish|atlantean merman mermaid merfolk|An upright torso flows into a long forked fish tail
manta|eel|manta stingray skate|A broad triangular kite narrows abruptly to a long fine tail
lobster|eel|lobster crayfish shrimp prawn|A segmented thorax and broad curved tail beneath a raised pair of pincers
armadillo|quadruped|armadillo|A low arch of overlapping armour bands with a thin bristled tail
donkey|yeti unicorn quadruped|donkey mule|A compact equine trunk beneath a short stiff mane~Two tall narrow ears
nightmare|unicorn|nightmare|Curve a heavy equine chest over a pointed trailing tail~A sharp mane marks the rising neck
raptor lizard|lizard|raptor velociraptor|Narrow raised chest and a long tail like a straight balancing beam
frogman|lizard|frogman slaad|A squat upright body under a rounded throat patch~A long, low amphibian mouth
ogre brute|demon|balrog bloodthirster|Monumental ribbed cuirass and a hooked tail encircle a hollow flame
living saucer|zombie|ufo|Overlapping domes join at a broad mechanical rim
scarab shell|ant|armored|Heavy domed breast with a two-part lower shell and prominent bevel
ratling|rodent humanoid|ratling|A raised rat trunk with crossed shoulder straps and curved tail~A whiskered muzzle
animated shield|golem|shield|Broad metal rim comes to a sharp point beneath a convex central boss
mirror|angel golem|mirror|Tall polished oval in an ornate frame with a broken diagonal reflection
needle insect|ant|insect|A narrow sharp-ended case with short jointed bristles
pirate|human|pirate corsair|Loose sash around an open coat with a knotted belt~A wide upturned hat
archer|human zombie|archer bowman|A slim diagonal quiver and a bow arc frame the torso
mounted figure|human|cavalry horseman|An upright torso rises over the shoulder hump of a long saddle-backed mount
crow healer|human|plague_doctor|An upright coat widens into a sealed robe~A long pointed mask and flat-brimmed hat
shaman|human|shaman|A thick woven mantle drapes over a short layered skirt and hanging talismans
archdemon|demon|pit_fiend|A deep chest with flaring ribbed sides above a thick tail
tusked demon|demon|nalfeshnee|A heavy rounded trunk and short bristles~Heavy tusks framing a boar snout
vulture demon|demon|vrock|Emaciated chest under a flaring feather mantle~Long hooked vulture beak
toad demon|demon|hezrou|A squat humped body under a warted back~A broad open toad mouth
fiend|demon|succubus incubus foocubus erinys|Upright horned figure with an arched back and a single barbed trailing tail
angelic figure|demon|fallen_angel|A broken halo hangs over an upright frame draped in torn feather fans
djinni|demon elemental|djinn djinni genie efreet ifrit|Upright draped figure tapers into a curling plume
drakefolk|dragon|dragon_girl dragon_man humanlike_dragon|An upright scaled torso with a high angled spine and a narrow curling tail
seahorse|eel dragon|seahorse|A steep upright arch ends in a tight curling tail~A tubular muzzle
seadragon|dragon|sea_dragon water_dragon|A long crest of fins traces the curve of a serpent-like body
horse dragon|dragon|horse_dragon|An equine barrel with scale ridges and a hooked draconic tail
marilith|demon|marilith|Upright humanoid chest rising from tightly stacked snake coils
arachnid torso|spider|spider_girl|A narrow upright torso rises in front of the rounded spider abdomen
werewolf|dog|werewolf|Braced shoulders and a jagged spine taper to a long brush~Sharp upright ears over a snarling muzzle
horned toad|lizard|horned_toad|Low spiny oval tapering to a distinct short tail~Two spikes project backward from the brow
sabretooth|feline|sabre_tooth_tiger saber_tooth_tiger|Heavy sloping shoulders over a tucked belly~Two oversized pale teeth descend past the chin
rookie|kop|recruit|A short closed tunic with a single bright button~A low broad peaked cap
spider dragon|dragon|spider_dragon|A segmented abdomen anchored behind an arched mass of scales
sail|bat|sail|A thin bowed triangular membrane and a taut spar
"""
_DEFAULT = {}
_WORDS = {}
_SHAPES = {}
for line in _PLANS.splitlines():
    if not line:
        continue
    shape, families, words, body = line.split('|')
    if shape in _SHAPES:
        raise ValueError('Duplicate body plan '+shape)
    _SHAPES[shape] = body
    for family in families.split():
        _DEFAULT.setdefault(family,shape)
        for word in words.split():
            k=family,word.replace('_',' ')
            if k in _WORDS:
                raise ValueError('Ambiguous body plan '+str(k))
            _WORDS[k] = shape

_DEFAULT.update({f:f for f in _DEFAULT if f in _SHAPES})
_DEFAULT.update(zouthern='marsupial',bad_food='living food',flyfish='flying fish')
# Qualified exact readings of SLEX's puns. No fuzzy correction of unrelated names.
_EXACT = {
 ('dog','xof'):'fox', ('quadruped','imipig'):'boar', ('vortex','vipertex'):'viper',
 ('spider','principal bongo'):'drum spider', ('bad_coins','gold mimic'):'mimic',
 ('mimic','gibbermimic'):'mimic', ('worm_tail','long worm tail'):'worm tail',
 ('ghost','minighost'):'ghost', ('bat','one winged bat'):'bat',

 ('jelly','acid tschelli'):'jelly',
}
_SOUND = {
 'MS_SHEEP':'sheep','MS_CHICKEN':'chicken','MS_COW':'bovine','MS_PARROT':'parrot',
 'MS_HOOT':'owl','MS_BARK':'hound','MS_NEIGH':'horse','MS_MEW':'cat','MS_CAR':'vehicle',
 'MS_BOT':'automaton','MS_ARREST':'constable','MS_SOLDIER':'soldier',
 'MS_NURSE':'human','MS_RUSTLE':'tree','MS_BARBER':'human','MS_SOCKS':'garment',
}
_SPECIES = {
 'M4_BAT':'bat','M4_RAT':'rat','M3_IS_MIND_FLAYER':'mind flayer',
 'M2_ELF':'elf','M2_DWARF':'dwarf','M2_GNOME':'gnome','M2_ORC':'orc',
 'M2_HOBBIT':'halfling','M2_GIANT':'giant','M2_VAMPIRE':'vampire',
 'M2_DEMON':'demon','M2_HUMAN':'human'
}
_HOST = {}
for (fam,word),shape in _WORDS.items():
    if shape in ('human','zombie','skeleton','mummy','lich','wraith','archfiend'):
        continue
    if word in ('elf','dragon','rat','giant','bat','newt','ant','orc','troll','cat','dog','spider',
                'kobold','goblin','gnome','dwarf','lizard','horse','gecko','quadruped','blob','hobbit',
                'eagle','snake','kraken','fish','chicken','monkey','imp','hydra','fox','kappa','ettin',
                'beetle','raven','drakeling','pig','drow','mole','naga','turtle','wolf','bear','minotaur',
                'centaur','ogre','yeti','golem','giant','worm','mindflayer','gargoyle','owl','falcon'):
        _HOST.setdefault(word,shape)
_HOST['fish']='fish'

def _read(m, words, flags, attacks):
    f = m['family']
    verdict=' '.join(words)
    default=_DEFAULT.get(f,'unresolved')
    if f=='ant' and verdict=='plunking embarked' and 'M3_SPIDER' in flags:
        return 'spider','traits','Use a spider shell for a webwalker with no head'
    if f=='lizard' and verdict=='sqaaker' and 'M1_AMPHIBIOUS' in flags:
        return 'frog','traits','Amphibious lizard class interpreted as a squat frog'
    if (f,verdict) in _EXACT:
        return _EXACT[f,verdict], 'name', 'Specific interpretation of '+m['name']
    if f=='worm_tail':
        return default,'family','Shared worm-tail and special display class'
    if 'M5_JONADAB' in flags:
        # Generated names are strings of unrelated dictionary words.
        # Generated races and noises can conflict too. Keep their base class.
        return default,'family','Generated phrase, use the '+f.replace('_',' ')+' family'
    if m['sound']=='MS_SHOE':
        shoe=next((w for w in reversed(words) if w in ('boot','sandal','sneaker','pump')),'living shoe')
        return shoe,'traits','MS_SHOE identifies animated footwear'
    if 'M4_BAT' in flags and f!='bat' and 'bat' not in words:
        return 'bat','traits','M4_BAT within the '+f+' class'
    if f=='wallmonst' and 'of' in words and words[-1] in ('clubs','spades','diamonds','hearts'):
        return 'card','name','Named playing card in '+words[-1]
    if f in ('nemese','archfiend') and 'M2_ORC' in flags and 'goblin' in words:
        return 'goblin','name','Goblin name and orc ancestry'
    if f in ('zombie','mummy','lich','ghost','wraith','vampire') and not set(words)&{'not','never'}:
        found=next((w for w in reversed(words) if w in _HOST),None)
        if found:
            return _HOST[found],'name','Host species '+found+' in '+f+' class'
    # Prefer a full compound, then the last family noun before a qualifying phrase.
    stop=next((i for i,w in enumerate(words) if i and w in {'of','with','who','without'}),len(words))
    for width in (3,2,1):
        for end in range(stop,width-1,-1):
            term=' '.join(words[end-width:end])
            shape=_WORDS.get((f,term))
            if shape and not (end>width and words[end-width-1] in ('not','never','non')):
                return shape,'name','Name contains '+term
    if f in {'angel','demon','archfiend','nemese','human','humanoid','giant','kop'} and 'M1_HUMANOID' in flags:
        for word in reversed(words):
            if word in {'mage','wizard','knight','priest','priestess','archer','thief','pirate','warrior','teacher','soldier','guard','elf'}:
                if ('human',word) in _WORDS:
                    return _WORDS['human',word],'name','Named role or species '+word
    if ('M1_HUMANOID' in flags and 'M1_ANIMAL' not in flags and
        f in ('human','humanoid','archfiend','nemese','ant','eye','jelly','blob','pudding','dog',
              'feline','rodent','spider','trapper','quadruped','fungus','eel','dragon','bad_coins')):
        for flag,shape in _SPECIES.items():
            if flag in flags:
                return shape,'traits',flag+' and humanoid anatomy'
        return 'humanoid','traits','M1_HUMANOID'
    if m['sound'] in _SOUND:
        return _SOUND[m['sound']],'traits',m['sound']
    if 'M1_SLITHY' in flags and f not in ('naga','worm','snake','eel','flyfish','dragon'):
        return 'snake','traits','M1_SLITHY'
    if 'M4_RAT' in flags:
        return 'rat','traits','M4_RAT'
    if f=='eye' and attacks & {'AT_EXPL','AT_BOOM'}:
        return 'sphere','traits','Bursting member of the eye class'
    return default,'family','Family resemblance to '+f.replace('_',' ')

_NUM={w:n for n,w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_UNITS={'head':'heads','headed':'heads','heads':'heads','legged':'legs','winged':'wings','tentacle':'tentacles','tailed':'tails','eyed':'eyes','armed':'arms'}
_LIMBS={
 'ant':'Three fine pairs of bent legs', 'clock ant':'Three pairs of angular legs',
 'spider':'Four pairs of splayed legs', 'harvestman':'Eight long arched legs',
 'scorpion':'Open pincers and four pairs of short legs', 'crab':'Two uneven pincers over a fringe of legs',
 'grasshopper':'Large folded hind legs', 'mantis':'Two sickle-like forelegs',
 'centipede':'Side fringe of angular legs', 'millipede':'Comb of short legs beneath',
 'ape':'Long forearms drop below the hips', 'troll':'Long arms hang past the waist',
 'centaur':'Separate fore and hind pairs of hooves', 'mole':'Broad digging claws'
}
_STAGE={
 'hatchling':'Shorten the body into a single bend and soften the crest',
 'newborn':'Round the body and keep the extremities close',
 'baby':'Enlarge the front relative to a short rounded trunk',
 'cub':'Oversize the front against compact rounded haunches',
 'young':'Stretch the trunk while keeping the ridges shallow',
 'adult':'Broaden the chest and give the flank a firm angle',
 'old':'Arch the back and break the contour with blunt ridges',
 'elder':'Deepen the shoulder line and widen the base',
 'ancient':'Build a broken ridge of tall, uneven plates along the back'
}
# Body construction and edge treatment supply real structural differences
# when the name provides nothing stable. Keep race and sound out of this
# pass. Some generator records carry conflicting race flags, or a vehicle
# sound on a mammal. This concerns silhouette, not stories about origins.
_FRAMES=(
 ('M1_SLITHY', 'coil', 'Curl the lower mass into a tapering S'),
 ('M1_HUMANOID','torso', 'Raise the front into a narrow-waisted upright torso'),
 ('M1_ANIMAL','flanks', 'Stretch the body into two uneven flank masses'),
 ('M1_AMORPHOUS','fluid base','Flatten the base into spreading lobes'),
 ('M1_TUNNEL','wedge', 'Widen the front into a digging wedge'),
 ('M1_CLING','overhang', 'Join the top to a narrow overhanging shelf'),
 ('M1_FLY','lifted core','Hang the main mass high and taper the underside'),
 ('M1_SWIM','keel','Pull the low edge into a keel'),
 ('M3_NONMOVING','plinth', 'Set the lower contour on a broad plinth'),
 ('M1_WALLWALK','split core','Offset the upper and lower halves across a dark cut'),
)
_EDGES=(
 ('M1_UNSOLID','mist', 'Break the outer arc into drifting wisps'),
 ('M1_THICK_HIDE','plates','Overlap two heavy plates along the back'),
 ('M1_AMORPHOUS','drip','Leave a hanging drop at the rim'),
 ('M3_SPIDER','web','Brace the flank with a triangular web'),
 ('M3_SLIME','slime','Trail a long thread from a rounded drip'),
 ('M1_TUNNEL','teeth','Cut wedge-shaped teeth along the leading rim'),
 ('M1_CONCEAL','hood','Fold a loose edge over the core'),
 ('M1_CLING','hooks','Break the upper outline with inward hooks'),
 ('M1_METALLIVORE','grinder','Inset a pair of bright crushing ridges'),
 ('M4_REFLECT','facets','Alternate tall and short mirrored facets'),
 ('M2_ROCKTHROW','boulder','Offset a small loose boulder from the silhouette'),
 ('M3_MIMIC','hinge','Cut a hinged seam across the central plane'),
 ('M1_REGEN','bud','Attach a smaller bud along a torn edge'),
 ('M4_GRIDBUG','stairs','Set the outline in right-angled stairs'),
)
_NAMED_DETAILS={
 ('jelly','pondrewanon'):'Tuck a round stolen coin into an asymmetric shoulder drape',
 ('ant','wallworker ant'):'Balance a squared block against the organic curves',
 ('ant','misinstruction reenlarged'):'Use a rigid upright armour crest to suggest rank',
 ('ant','bread and butterfly'):'Square off the upper lobes into bread-slice profiles',
 ('ant','mimic ant'):'Place a decoy spot on the rear segment',
 ('spider','principal bongo'):'Cut a single central gaze aperture in the shell',
 ('mimic','gibbermimic'):'Open a second chattering seam across the upper half',
 ('golem','cardboard golem'):'Flare open the folded top flaps',
 ('turret','almost empty perfume dispenser'):'Drop the fill line to a narrow band at the base',
 ('bad_food','radio plant'):'Bend one stem into an aerial with a signal arc',
 ('bad_food','kop pie'):'Give the pastry a small peaked police cap',
 ('bad_coins','gakcoin'):'Curl a strip of scrap and a sling around the rim',
 ('bad_coins','gold mimic'):'Arch the hinge around a thick coin edge',
 ('fungus','lich lichen'):'Fold the crust into an empty ragged cowl',
 ('dog','xof'):'Turn the muzzle back over a curling brush',
 ('eye','cubic eye'):'Square off the rim into a stepped cube',
}

# Additional geometric instructions independent of hue, slot and spelling
# outside these terms. Named roles and body descriptors alter the actual
# outline rather than earning distinction via a different paint treatment.
_CUTS=(
 ('ant','soldier', 'jawed', 'Extend two oversized cutting jaws', 'head'),
 ('ant','worker','carrier','Flatten the chest and raise the abdomen', ''),
 ('ant','queen','brood','Make the rear segment wider than the front two combined',''),
 ('ant','winged','veins','Spread two translucent blades above the middle bead',''),
 ('ant','armored armoured','carapace','Arch a second ridge over the waist',''),
 ('dog','skeletal','rib cage','Expose a thin arch of ribs beneath the spine',''),
 ('dog','fog','mist','Fade the tail into low horizontal wisps',''),
 ('feline','fluffy','tufts','Raise alternating tufts along the rounded back',''),
 ('feline','lazy sleepy','curl','Wrap the spine tightly around a hollow curl',''),
 ('dragon','wimpy','narrow','Thin the rib cage and exaggerate the tail curl',''),
 ('dragon','great','crest','Deepen the chest and stretch the upper ridge',''),
 ('spider','zebra','striped','Alternate a broad front pair of legs with narrow rear pairs','limbs'),
 ('spider','frostbite','rimed','Cut the outer edges into sharp icicle points',''),
 ('spider','lure','lure','Extend a glowing bulb on one angled thread',''),
 ('spider','trapdoor','burrow','Break a half-open lid with a low round front',''),
 ('fungus','shrieking sound sounder noise','horn','Open the top into a fluted horn',''),
 ('fungus','thorn sharp','hooks','Prick the upper rim with swept hooked points',''),
 ('fungus','hungry','cup','Hollow a broad feeding cup beneath a curled lip',''),
 ('fungus','wind','bent','Bend the outermost growths in the same direction',''),
 ('fungus','sucker','cups','Attach two small suction rings at the outer edge',''),
 ('fungus','glitched','fracture','Displace two horizontal strips of the core',''),
 ('golem','iron steel metallic','slabs','Build broad shoulders from interleaved flat panels',''),
 ('golem','wood wooden straw','splinters','Break the shoulders into angled splinters',''),
 ('golem','clay flesh wax','soft','Round the midsection and fold one side inward',''),
 ('golem','glass crystal diamond','shards','Break the outer plane into long faceted prisms',''),
 ('vortex','tornado whirlwind','funnel','Draw the lower third into a narrow off-centre funnel',''),
 ('zombie','crawling','low','Pull the whole trunk low over a dragging hem',''),
 ('mummy','tangled tanglederp','ribbon','Throw a loop of cloth around the front',''),
 ('human humanoid gnome orc','smith','apron','Widen the apron and weight one shoulder with a thick pad',''),
 ('human humanoid gnome orc','merchant trader','pack','Build the rear into a high stepped pack with dangling straps',''),
 ('human humanoid gnome orc','assassin rogue thief','hood','Turn a hooded profile below a raised shoulder','head'),
 ('human humanoid gnome orc','shaman','ruff','Fan a collar of long uneven feathers',''),
 ('human humanoid gnome orc','king lord master','collar','Raise the collar into two unequal peaks',''),
 ('human humanoid gnome orc','queen princess','mantle','Flare a mantle into a long split train',''),
 ('human humanoid gnome orc','archer','arc','Frame the figure with a tall bent bow',''),
 ('human humanoid gnome orc','captain','rank','Build a second tier across the shoulders',''),
 ('human humanoid gnome orc','guard warrior fighter soldier','plate','Set an angular guard plate off one shoulder',''),
 ('human humanoid gnome orc','healer nurse','satchel','Widen the waist on one side with a strapped case',''),
 ('*','thin skinny scrawny slender emaciated','thin','Pinch the middle into a narrow bridge',''),
 ('*','fat plump bloated','round','Balloon the flank over a narrowed base',''),
 ('*','swarm school flock','swarm','Break the mass into a leader and two much smaller echoes',''),
 ('*','hairy shaggy','tufted','Cut uneven tufts along the broadest arc',''),
 ('*','spiny spiked thorned','spined','Raise short offset spikes along the back',''),
)
_SKETCH={}
for scope,terms,tag,change,need in _CUTS:
    for family in scope.split():
        for term in terms.split():
            _SKETCH[family,term]=tag,change,need

def classify(m):
    words=re.findall(r'[a-z0-9]+',m['name'].casefold())
    flags=set(m['flags'])
    attacks={a[0] for a in m['attacks']}
    f=m['family']
    shape,method,basis=_read(m,words,flags,attacks)
    natural=set(words) if 'M5_JONADAB' not in flags else set()
    headless='M1_NOHEAD' in flags or 'headless' in natural
    blind='M1_NOEYES' in flags or 'eyeless' in natural
    limbless='M1_NOLIMBS' in flags or 'limbless' in natural
    constraints=[label for active,label in ((headless,'Omit a separate head'),(blind,'Omit eyes'),(limbless,'Omit arms and legs'),('M1_NOHANDS' in flags and not limbless,'Omit hands')) if active]
    core,_,face=_SHAPES.get(shape,'Keep the existing glyph pending a new family review').partition('~')
    if headless:
        core={
          'dragon':'A broad ribbed breast narrows to a long scaled tail',
          'jabberwock':'A twisted tail crosses a pear-shaped trunk',
          'unicorn':'A rounded equine flank trails a streaming tail',
          'naga':'A tall scaled column rises over a double loop',
          'gazer':'A central iris with several satellite stalks of unequal height',
          'goat':'Angular shoulders, dipped back and a short raised tail',
          'hydra':'A scaled dome with several flat-topped stumps',
          'ettin':'Two uneven shoulder humps frame an empty notch',
        }.get(shape,core)
    if blind and shape in {'eye','gazer'}:
        core='An opaque floating orb with a broken outer ring'
    if 'wingless' in natural and shape=='bat':
        core='Compact furred body with a bare curved back'
    if shape=='bat' and 'one winged' in ' '.join(words) and natural:
        core='A compact body balanced to one side by a single scalloped membrane'
    if shape=='bat' and 'tuit' in natural:
        if 'angular' in natural:core='A kite-shaped bat body between sharply swept wings'
        if 'round' in natural:core='A circular bat body cradled between rounded cupped wings'
    bits=[core]
    if face and not headless:bits.append(face)
    details=[]
    for a,b in zip(words,words[1:]):
        n=_NUM.get(a,int(a) if a.isdigit() and len(a)<4 else 0)
        part=_UNITS.get(b)
        if not n or not part or not natural:continue
        if (headless and part=='heads') or (blind and part=='eyes') or (limbless and part in ('arms','legs')):continue
        details.append(f'{n} '+(part[:-1] if n==1 else part))
    if details:
        bits.append('Show '+', '.join(details)+(' in two staggered rows' if any(int(t.split()[0])>8 for t in details) else ''))
    elif not limbless and shape in _LIMBS:
        bits.append(_LIMBS[shape])
    if shape=='bat' and 'tuit' in natural:
        details.extend(t for t in ('angular','round') if t in natural)
    if f in ('zombie','mummy','lich','ghost','wraith') and shape in _HOST.values():
        bits.append(dict(mummy='Wrap the original shape in crossing cloth bands',zombie='Break one side of the contour to expose bone',lich='Frame the host in a ragged ritual collar',ghost='Leave the trailing edge translucent',wraith='Stretch the base into wisps')[f])
        details.append(f)
    if f=='dragon' and shape in ('dragon','drake','pseudodragon','mantidragon') and 'M1_FLY' in flags and 'wingless' not in natural:
        bits.append('A swept membrane rises over the spine')
        details.append('sail')
    bespoke=_NAMED_DETAILS.get((f,' '.join(words)))
    if bespoke:
        bits.append(bespoke)
    elif method=='family' and f!='worm_tail':
        seen=set()
        for options in (_FRAMES,_EDGES):
            for flag,label,prompt in options:
                if flag in flags and flag not in seen:
                    seen.add(flag)
                    bits.append(prompt)
                    details.append(label)
                    break
        if seen:
            basis+=' · '+' / '.join(sorted(seen))
    elif natural and f!='worm_tail' and m['sound']!='MS_SHOE':
        for token in words:
            cue=_SKETCH.get((f,token),_SKETCH.get(('*',token)))
            if cue:
                tag,text,need=cue
                if (need=='head' and headless) or (need=='limbs' and limbless):continue
                bits.append(text)
                details.append(tag)
                break
    for stage,detail in _STAGE.items():
        if stage in natural and f not in ('worm_tail','bad_coins','light','wallmonst','turret','trove'):
            bits.append(detail)
            details.append(stage)
            break
    return dict(shape=shape,method=method,basis=basis,outline='. '.join(bits)+'.',variant=', '.join(details),constraints=constraints)
