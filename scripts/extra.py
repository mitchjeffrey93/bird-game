# Hand-written data for species added by the multi-region build.
# NAMES: BirdLife Australia name where it differs from eBird's. HAB: habitat tags
# (W wetlands, C coast & mangroves, R rainforest, B bushland & woodland, U gardens & suburbs, O open country & farms).
# IDF: short "key features" line shown with the answer.
NAMES = {
 'runher1': 'Nankeen Night-Heron',
}
DESC = {  # used only where iNaturalist has no Wikipedia summary
 'eursta': 'The common starling (Sturnus vulgaris) is a medium-sized passerine native to Europe and western Asia. It was introduced to Australia in the 1850s and is now widespread in the south-east, nesting in tree hollows and roofs and gathering in large, noisy flocks.',
}
# Species where males and females look clearly different (photo 2 shows a female)
DIMORPHIC = set('''eurbla suplyr1 houspa rerpar1 glbcoc1 rosrob1 easspi1'''.split())
HAB = {}
IDF = {}
def add(block):
    for line in block.strip().splitlines():
        c, h, t = [x.strip() for x in line.split('|')]
        HAB[c] = h; IDF[c] = t

# Sydney & Central Coast
add("""
ausrav1|UOB|All-black crow with white eye and shaggy throat hackles; slow, wailing "aah-aah-aaaah" ending in a drawn-out moan.
redwat1|UB|Large streaky grey-brown honeyeater with pink-red wattles below the eye and a yellow belly patch. Loud, harsh "chock".
easspi1|BUR|Small honeyeater with a very long, fine down-curved bill; chestnut throat patch and white flashes in a black tail.
easros1|UOB|Red head and breast with a white cheek patch, yellow belly and scalloped black-and-yellow back.
nehhon2|UBC|Black and white streaky honeyeater with big yellow wing panels and a white eye. Busy and noisy.
criros2|BRU|Rich crimson with blue cheeks, blue wings and tail. Young birds are mostly green.
rewbul|U|Brown and white with a tall black crest, red cheek patch and red under the tail. Introduced.
eursta|UO|Glossy black with purple-green sheen and pale spots in winter; pointed yellow bill when breeding. Introduced.
muslor1|BU|Green lorikeet with a red forehead and red band behind the eye, blue crown. Screechy, fast flocks.
yeltho1|B|Tiny thornbill with a yellow belly, brown ear patch with fine pale streaks and a dark eye.
strtho1|BR|Tiny olive thornbill with a cream-streaked forehead and brown cap; lives in the canopy of eucalypts.
lobcor1|OU|White cockatoo with a long pale upper bill used for digging, and a red-pink band across the throat.
eurbla|UB|Male all-black with an orange-yellow bill and eye-ring; female dark brown. Introduced.
suplyr1|R|Large brown ground bird; male has a long lacy tail. Superb mimic of other birds' calls.
houspa|UO|Small brown finch-like bird; male has grey crown and black bib, female plain buff with a pale eyebrow. Introduced.
rerpar1|OU|Slim parrot: male bright green with a red rump and yellow belly; female olive-green. Often feeds on the ground.
whchon2|BC|Black and white honeyeater with a big white cheek patch, dark eye and yellow wing panels.
whnhon2|BR|Olive honeyeater with a black head, thin white nape band and red skin above the eye.
whehon1|B|Olive-green honeyeater with a black face and throat, grey crown and a bold white ear patch.
rosrob1|RB|Small grey robin; male has a rose-pink breast, female plain grey-brown. Fans and flicks its tail.
grygos1|BR|Hawk that is pale grey above and white below with yellow legs and red eye; also an all-white form.
perfal|COU|Powerful falcon with a black hood and thick black "moustache", barred pale underparts. Very fast dives.
ausgan1|C|Large white seabird with a pale yellow head, black wingtips and black tail centre. Plunge-dives for fish.
batgod|CW|Large wader with a long, slightly upturned bill. Mottled grey-brown; brick-red in breeding plumage.
glbcoc1|B|Dark brown-black cockatoo with red tail panels; female has yellow patches on the head. Feeds on she-oak cones.
soooys1|C|All-black oystercatcher with a long red bill, red eye-ring and pink legs. Rocky shores.
azukin1|WR|Tiny kingfisher, deep blue above and orange below, with a long black bill. Darts low along creeks.
brhhon1|B|Plain olive-brown honeyeater with a brown head and pale cream eye-ring. Small chattering groups.
powowl1|RB|Australia's largest owl: big, dark, with heavy chevron barring below and yellow eyes. Deep "woo-hoo" call.
sqtkit1|B|Long-winged rusty kite with a pale face and a square-ended tail. Glides low over the treetops.
whphon1|OBW|Plain grey-yellow honeyeater with a thin white plume on the side of the neck. Common near inland water.
rensti|CW|Tiny wader with a short black bill and black legs; grey-white in summer, rusty face and neck when breeding.
rocwar1|B|Small brown bird with a rusty belly and a cocked tail. Hops over sandstone rocks and caves.
runher1|WU|Stocky heron: rich cinnamon back, white below, black crown with white plumes. Feeds at dusk and night.
aushob1|OBU|Small dark falcon with a black hood, white half-collar and rufous-streaked underparts. Agile hunter of birds.
gyttat1|CW|Medium grey wader with plain grey back, white eyebrow and short yellow legs. Bobs its tail.
oltthr1|RB|Large thrush with bold scaly black-and-gold patterns. Quiet, feeds on the forest floor.
whtnee|O|Large swift with a white throat and white under the tail; very fast, often in flocks before storms.
whwcho1|BO|Black bird with a red eye and white wing patches that show in flight. Noisy family groups on the ground.
yethon3|B|Olive honeyeater with a black face mask, bright yellow throat and a yellow ear tuft.
eurgol|UO|Small finch with a red face, black-and-white head and yellow wing bars. Introduced.
""")
