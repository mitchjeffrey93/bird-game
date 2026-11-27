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
DIMORPHIC = set('''eurbla suplyr1 houspa rerpar1 glbcoc1 rosrob1 easspi1
olbsun2 rtbcoc1 faiger1 crifin1 vicrif1 shifly1 lovfai1 soulog1 scarob2 gagcoc1 aussho1 blbduc1 flarob1 suppar1
musduc1 whwtri1 recrob1 zebfin2 cockat rewpar1 varfai1 whfcha1 hoorob1 pinrob1 mallar3 satfly1 souemu1 splfai1
recpar1 rewfai1 wesspi1 wesros1 crebel1 whwfai1 oracha1 cricha1 mulpar1 rucemu1 gilwhi1 brbfly1 lesfri whbwhi2
rehmyz1 blahon1 piehon1 ausshe1 slbblc1 broson1 regpar1 redthr1 cresht1'''.split())
# Domestic or escaped birds left out of every region
EXCLUDE = set('musduc helgui compea afcdov1'.split())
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

NAMES.update({
 'olbsun2': 'Olive-backed Sunbird', 'whbcus1': 'White-bellied Cuckoo-shrike', 'dusmyz5': 'Dusky Myzomela',
 'orfscr1': 'Orange-footed Scrubfowl', 'greori1': 'Green Oriole', 'nutman': 'Nutmeg Mannikin', 'whimbr5': 'Whimbrel',
 'bowsht1': "Bower's Shrike-thrush", 'lovfai1': 'Lovely Fairy-wren', 'varfai1': 'Purple-backed Fairy-wren',
 'btnhen1': 'Black-tailed Native-hen', 'tanhen1': 'Tasmanian Native-hen', 'pagplo': 'Pacific Golden Plover',
 'fotswi': 'Fork-tailed Swift', 'splfai1': 'Splendid Fairy-wren', 'rewfai1': 'Red-winged Fairy-wren',
 'whwfai1': 'White-winged Fairy-wren', 'sinbus6': "Horsfield's Bushlark", 'rucemu1': 'Rufous-crowned Emu-wren',
 'souemu1': 'Southern Emu-wren', 'grocus1': 'Ground Cuckoo-shrike', 'bkbkit1': 'Black-breasted Kite',
 'grsplo': 'Greater Sand Plover', 'lessap2': 'Lesser Sand Plover', 'rehmyz1': 'Red-headed Myzomela',
 'pincoc1': "Major Mitchell's Cockatoo",
})

# Wet Tropics & Cairns
add("""
olbsun2|URC|Tiny, with a long curved bill; olive back and yellow belly, male has a glossy blue-black throat.
helfri1|UCR|Large grey-brown friarbird with a bare dark face and a knob-less bill; loud, raucous calls.
whbcus1|B|Like a small Black-faced Cuckoo-shrike but with only a black mask through the eye and a whiter belly.
yelhon1|BU|Plain bright yellow-green honeyeater with no strong markings; loud, rollicking whistles.
yeshon1|RU|Olive honeyeater with a small round yellow ear spot and yellow gape; rattling "machine-gun" call.
brbhon1|WB|Plain brown above, pale below with faint scalloping; builds hanging nests over water.
dusmyz5|RBC|Small all-dusky brown honeyeater with a fine down-curved bill. Very plain.
rtbcoc1|OB|Big black cockatoo; male has bright red tail panels, female yellow-spotted with orange-barred tail.
ausswi1|ROC|Small dark swift-like bird with a pale grey rump; flutters and glides over forest, often in groups.
orfscr1|RC|Chunky dark ground bird with a small crest and big orange feet; builds huge mounds of leaf litter.
grahon5|RB|Small olive honeyeater with a small yellow crescent ear patch; tricky to tell from Yellow-spotted.
metsta1|URC|Glossy purple-green with a bright red eye; noisy colonies of hanging nests in tall trees.
blabut1|RC|Large all-black butcherbird with a heavy blue-grey and black hooked bill.
greori1|RB|Bright yellow-green oriole with a pinkish-red bill and red eye; liquid bubbling song.
torimp1|RCU|Big white pigeon with black flight feathers and tail; flocks commute between islands and coast.
machon2|RU|Black-and-white streaked honeyeater with a yellow ear patch and pale eye. Wet Tropics only.
blwkoo1|BO|Kookaburra with a pale streaky head (no dark eye stripe), pale eye and lots of blue in the wing.
defpar1|R|Tiny chunky green parrot with a red-and-blue face; flies fast and high, squeaky "zeet".
libcuc1|RB|Small bronze-cuckoo with a red eye-ring (male) and barred white underparts.
nutman|OU|Small brown finch with a chocolate face and scaly brown-and-white belly. Introduced.
faiger1|R|Tiny grey-olive warbler with pale yellow belly; male has a black throat with white spot.
grebow1|BU|Large grey-brown bowerbird with a lilac nape crest; builds avenue bowers decorated with white objects.
wawduc1|W|Duck with long legs and neck, rich chestnut body and long creamy flank plumes; whistling calls.
wofdov1|R|Large colourful pigeon: purple breast, yellow belly, green back. Deep "wollack-a-woo" call.
payrob1|R|Small robin with grey head, olive back and pale yellow underparts; white lores in north.
crifin1|OW|Bright crimson finch with a long tail; male red-faced with black belly. Tall grass near water.
labger1|RCW|Small brown gerygone with a pale eye; builds untidy hanging nests over creeks.
vicrif1|R|Male velvet-black with glossy blue throat; female brown with buff barred belly and curved bill.
blnsto1|W|Very tall white-and-black stork with a glossy green-black head and neck and bright red legs.
grywhi2|R|Plain olive-grey whistler with a slightly paler throat; rich, sweet song.
yebboa1|R|Tiny yellow bird with a very broad flat bill; black-and-white head.
emedov3|RB|Ground dove with emerald-green wings, pinkish body and a red bill.
soucas1|R|Huge flightless bird, glossy black with a blue-and-red neck and a tall casque on its head.
spocat2|R|Green bowerbird with fine white spots on head and breast and a red eye; cat-like wailing call.
pacbaz1|BR|Grey-headed hawk with a small crest, bold rufous barring on the belly and yellow eyes.
whimbr5|CW|Large wader with a long down-curved bill and striped crown; rippling "titititi" call.
radshe1|WC|White duck with a dark chestnut breast band and back, pale bill and eyes.
whghon1|BUW|Plain grey-olive honeyeater with a pale whitish spot at the gape; loud ringing calls.
shifly1|WRC|Male glossy blue-black; female chestnut back with white belly and black head. Mangroves and creeks.
bowsht1|R|Shrike-thrush with rufous underparts and dark-streaked throat. Highland rainforest.
grekno|CW|Medium wader, grey with black-spotted breast; long straight bill. Migrant to tidal flats.
lovfai1|RB|Male bright blue head and black throat; female blue-grey with white face. Long cocked tail.
brihon1|R|Dark honeyeater with yellow bridle stripe and pale ear spot. Highland rainforest.
gyhrob2|R|Robin with a grey head, olive back and white wing bar; hops on the rainforest floor.
pacreh1|C|Heron of rocky shores, usually all slate-grey (sometimes white) with a white throat.
""")

# NSW North Coast
add("""
rcfdov1|R|Small green fruit-dove with a pink-red crown, grey breast and orange-yellow belly.
soulog1|R|Small brown ground bird with spine-tipped tail; male white throat, female orange throat. Scratches leaf litter.
auonig1|B|Tiny grey nightjar-like bird with big dark eyes and black head bands; peeps out of tree hollows.
litter1|C|Small tern with a black cap, white forehead and yellow bill when breeding.
comter|C|Medium tern with black cap and grey wash; dark bill outside breeding. Northern migrant.
forrav1|BR|Large raven with a shorter tail and deep, slow "aah-aah" calls.
resfly1|BO|Black-and-white flycatcher with no black throat; hovers low making a grinding "scissor" call.
""")

# Canberra & Southern Highlands
add("""
yertho1|OBU|Thornbill with a bright yellow rump and black-and-white spotted forehead; feeds on the ground.
litrav1|OU|Black raven with white eye; rapid guttural "kar-kar-kar" and flicks wings as it calls.
aussho1|W|Male has blue-grey head with a white crescent; huge spatula bill.
pieduc1|W|Small zebra-barred duck with a square-ended bill and a tiny pink ear spot.
scarob2|B|Male black with white forehead spot and scarlet breast; female brown with pale red wash.
gagcoc1|BU|Grey cockatoo; male has a red head and wispy crest. Creaky-gate call.
weebil1|B|Australia's smallest bird: plain yellow-brown with a stubby pale bill and pale eye.
hohgre1|W|Small grebe with grey head streaked with fine white hairs when breeding. Prefers open water.
burtho1|B|Brown thornbill with a buff rump and scaled forehead; plain pale eye.
duswoo1|BO|Dusky brown woodswallow with white leading edge to the wing; glides and perches in groups.
freduc1|W|Dark grey-brown duck finely freckled with white; peaked head shape.
litgra1|W|Small streaky brown bird in reeds; mournful three-note whistle.
spewar3|B|Small brown warbler with heavily black-speckled pale underparts and pale eye stripe.
suppar1|BO|Slender green parrot; male yellow face with red throat band.
brofal1|O|Brown falcon with dark tear-drop marks below the eye; perches on poles and dead trees.
blbduc1|W|Male chestnut with a bright sky-blue bill and stiff black tail; dives.
flarob1|BO|Male orange-red breast and throat, charcoal back; female brown.
latsni1|W|Long-billed brown snipe with striped head; bursts from wet grass in a zigzag flight.
spocra2|W|Dark slate-grey crake with a red eye and red legs; creeps in reed beds.
grycur1|BU|Grey currawong with white under the tail and in the wing, yellow eye; ringing "clink" call.
auscra1|W|Crake with white spots on brown back, grey face and bright red eye; red base to the bill.
varsit8|B|Small grey bird spiralling down branches upside down, often in noisy groups.
yebspo1|W|White spoonbill with a pale yellow spatula-shaped bill and legs.
ausshe1|WO|Large duck with chestnut breast and dark green head; female has white eye ring.
skylar|O|Streaky brown with a small crest; sings continuously while hovering high. Introduced.
wesger1|B|Plain grey-brown gerygone with white in the tail; long, rising and falling song.
musduc1|W|Dark grey duck that sits low in water; male has a big lobe under the bill.
pilotb1|R|Dark brown ground bird with rufous throat; fans its tail. Often with Superb Lyrebirds.
colspa1|BU|Small hawk with fine rufous barring below and long thin legs; square-ended tail.
fushon1|B|Dull olive-brown honeyeater with black-and-yellow ear plume.
liteag1|BO|Small stocky eagle with feathered legs; pale and dark forms; 'M' pattern under the wing.
palcuc1|BO|Grey cuckoo with dark eye stripe; rising scale of whistles.
whwtri1|OB|Male black and white with grey back; female brown. Showy display flights.
baicra1|W|Tiny crake with white-speckled brown back and barred black-and-white flanks.
grcgre1|W|Large grebe with chestnut-and-black ruff and crest; elegant courtship dances.
""")

# Inland NSW
add("""
spchon1|BO|Honeyeater with a pink-based bill and cream cheek patch; mottled pale breast.
brotre2|B|Brown treecreeper with black streaked throat; spirals up trunks and feeds on the ground.
apostl1|OB|Grey bird with brown wings; noisy groups of about 12; builds mud nests.
yetmin1|OB|Grey miner with yellow face skin and rump; white edges to the tail.
polpar1|BO|Green parrot with a yellow collar; dark head or green head depending on race.
gycbab1|B|Grey-crowned babbler with pale crown stripe and dark mask; noisy family groups.
jacwin1|OB|Plain grey-brown robin with white outer tail feathers it wags side to side.
recrob1|OB|Male black-and-white with a red cap and red breast; female brown with red cap.
rekdot1|W|Small plover with black breast band and chestnut patches; red knees.
rufson1|OB|Brown songlark with a rufous rump; sings from perches and in flight.
inltho1|B|Thornbill with a rufous rump and streaky breast; tail often cocked.
zebfin2|OB|Tiny finch with a red bill; male orange cheek, zebra-barred throat, chestnut flanks.
cockat|O|Grey parrot with a crest and white wing patch; male yellow face with orange cheeks.
rewpar1|OB|Male bright green with black back and big red wing patch; female duller.
sinhon1|BO|Grey-brown honeyeater with a black stripe through the eye and yellow below it.
varfai1|BO|Male bright blue head and black chest with chestnut shoulders; female grey with red eye-ring.
bluebo1|OB|Brown-grey parrot with blue face and yellow belly with red belly patch.
btnhen1|WO|Dark moorhen with green bill and red legs; tail held up and flicked. Erupts in flocks.
diafir1|OB|Finch with white spots on black flanks, red bill and red rump.
whbbab3|B|Small brown babbler with white eyebrow; noisy groups.
whbwoo5|OB|Woodswallow with blue-grey back and deep chestnut belly; male has a white brow.
""")

# Melbourne & Port Phillip
add("""
swahar1|WO|Harrier with white rump; quarters low over reeds and wet paddocks.
eurgre1|U|Green finch with yellow wing and tail patches. Introduced.
pacgul1|C|Very large gull with heavy yellow bill tipped red; black back and tail band.
whfcha1|WO|Male white face and black breast band; female browner.
hobcuc1|BO|Bronze-cuckoo with dark eye stripe and incomplete barring.
recplo1|C|Tiny plover with a rufous cap and nape.
shtsan|WC|Medium wader with a rusty cap and arrowhead spots on the breast.
strfie1|O|Brown bird with streaks and a pale eyebrow; stays low in saltmarsh and grass.
cabgoo1|O|Grey goose with a lime-green cere and pink legs.
brolga1|WO|Tall grey crane with red head and grey crown; famous dancing displays.
cursan|CW|Medium wader with long, slightly curved bill and white rump.
renavo1|W|White and black wader with a chestnut head and upturned bill.
""")

# Regional Victoria
add("""
emu1|OB|Very large flightless bird with shaggy brown-grey feathers and a blue throat.
blfcor1|C|Black cormorant with black face and white throat and breast.
kelgul|C|Large black-backed gull with a yellow bill; smaller bill than Pacific Gull.
hooplo2|C|Small plover with a black hood, white collar and red-tipped bill on ocean beaches.
hoorob1|BO|Male black hood and white below; female grey-brown.
crehon2|BR|Grey honeyeater with yellow wing patches and black crescent on the breast.
brubro1|B|Pigeon with chestnut throat and bronze wing patches.
puclor1|B|Small green lorikeet with a purple crown and red-orange forehead.
""")

# Tasmania
add("""
greros2|BRU|Large rosella with a yellow head and body, red forehead and blue cheeks.
tanhen1|WO|Large flightless rail with olive back, grey underparts and a white flank patch.
yelwat1|BU|Large streaky wattlebird with long hanging yellow-orange wattles.
yethon1|BU|Olive honeyeater with grey crown and bright yellow throat.
blacur2|BRU|All-black currawong with yellow eyes and only a little white in the tail.
blhhon1|B|Small honeyeater with an all-black head and olive back.
tasscr1|R|Dark brown scrubwren with white eye and faint pale markings.
tastho1|BR|Thornbill with a white undertail and grey-brown face with a red eye.
dusrob1|BO|Plain brownish-grey robin with white wing stripe.
stbhon2|B|Honeyeater with a white nape and strong bill; strips bark.
mallar3|WU|Male green head and white collar; female mottled brown. Introduced.
pinrob1|RB|Male charcoal with a pink breast; female brown.
beafir1|BO|Finch with a red rump, red bill and fine black barring.
oliwhi1|BR|Grey-headed whistler with olive back and buff belly.
scrubt2|R|Small brown bird with a white throat; creeps on trunks like a treecreeper.
souboo3|B|Small brown owl with spotted underparts; "more-pork" call.
whcalb1|C|Large albatross with white head, grey back and a dark thumbprint in the underwing.
fospar1|B|Tiny pardalote with plain green back and lots of white spots on the wings.
shtshe|C|Dark brown shearwater with a short tail; huge flocks off the coast.
swipar1|BU|Green parrot with red face and red under the wings.
banlap1|O|Lapwing with a black breast band and red lores.
blwpar3|O|Olive green parrot with a blue wing patch and yellow belly.
litpen1|C|Small blue penguin.
satfly1|BR|Male glossy blue-black with white belly; female grey with orange throat.
norgip1|C|Huge brown petrel with a heavy reddish-tipped bill.
bkbalb|C|Albatross with dark eyebrow and orange-yellow bill.
bulalb2|C|Albatross with grey head, white crown and a yellow stripe on the bill.
dobplo1|CW|Small plover with two breast bands, black and chestnut.
royalb2|C|Very large albatross with white body and mostly white wings.
wispet|C|Tiny dark storm-petrel with white rump; skips over waves.
antalb1|C|Very large albatross with dark-flecked body and white face.
sooshe|C|Dark shearwater with silvery underwings.
pagplo|CW|Golden-spangled plover; black face and belly in breeding plumage.
cappet|C|Black-and-white checked petrel.
comgre|WC|Large grey wader with slightly upturned bill and green legs.
faiter2|C|Small tern with a black cap that stops before the eye.
souemu1|BW|Tiny brown bird with a very long wispy tail; male blue throat.
whcpet1|C|Large dark petrel with a pale bill and white chin.
gybstp1|C|Small storm-petrel with grey back and white belly.
grwpet3|C|Dark petrel with long wings and grey face.
""")

# Adelaide & surrounds
add("""
elepar1|OB|Olive-yellow parrot with a blue forehead band edged in pale blue.
cresht1|B|Black-and-white striped head with a crest, olive back and yellow belly; heavy bill for stripping bark.
bansti1|WC|White stilt with a chestnut breast band; huge flocks on salt lakes.
chrhea1|B|Small brown bird with white eyebrow, streaked throat and chestnut rump.
fotswi|O|Dark swift with a white rump and forked tail; arrives with summer storm fronts.
whiter2|W|Grey tern with black cap and white cheeks; dips to the water surface.
""")

# Perth & South-West
add("""
laudov1|U|Small dove with a pinkish head, rufous back and a speckled necklace. Introduced.
splfai1|B|Breeding male entirely bright blue with black bands; female grey-brown with blue tail.
slbblc1|BU|Black cockatoo with white cheek patch and white tail panels; short bill.
whbscr3|BR|Scrubwren with white eyebrow and a spotted throat.
recpar1|BU|Green parrot with red cap, purple breast and yellow cheeks.
litwat1|BU|Small dark streaked wattlebird with no wattles; silver-streaked cheeks.
rewfai1|BR|Male blue head and back with chestnut shoulders; female grey-brown with red eye-ring.
whnhon3|B|Black-headed honeyeater with a white nape band and red eye skin.
wesspi1|B|Spinebill with chestnut throat; male has a reddish breast band.
whbrob1|BR|Grey robin with a white breast.
wesros1|BO|Small rosella; male red head and belly with yellow cheeks.
reefir1|BR|Finch with a red rump, red bill and red ear patch; fine black barring.
westho1|B|Plain thornbill with a pale rump and pale streaked forehead.
comsan|WC|Small wader with a white shoulder notch; bobs constantly.
yephon1|B|Yellow honeyeater with streaky breast and a bright yellow neck plume.
whtblc1|B|Black cockatoo with white tail panels and a long upper bill.
gybrob1|B|Robin with a grey back and bright yellow belly.
bkbplo|C|Grey plover with black armpits; stocky wader.
blfwoo1|O|Grey-brown woodswallow with a small black face.
briter1|C|Tern with a dark grey-brown back and white forehead.
wesbri1|B|Brown bird with a long tail; secretive, sings loudly from thick heath.
weswhi1|B|Olive whipbird with a small crest and black-and-white throat.
nosbir1|B|Secretive brown bird with a loud ringing song; scarce.
regpar1|B|Yellow parrot with dark blue-black wings and tail.
gloibi|W|Dark ibis with a glossy green-purple sheen.
rocpar1|C|Olive parrot with blue forehead band, coastal rocks and islands.
rudtur|C|Stocky wader with orange legs; flips stones and seaweed.
ruftre3|B|Treecreeper with rufous underparts and a grey crown.
""")

# Outback Queensland
add("""
diadov1|OB|Tiny grey dove with white spots on the wings and red eye-ring.
budger|OB|Small green-and-yellow parrot with barred back; huge flocks after rain.
spipig2|O|Rusty pigeon with a tall crest and black-and-white face; lives in spinifex.
spobow1|BO|Bowerbird with buff spots and a lilac nape; mimic.
crebel1|BO|Male black-and-white face and crest; sings a ventriloquial "pan-pan-panella".
maswoo1|O|Grey woodswallow with black face edged in white.
rebkin2|O|Kingfisher with greenish streaked crown and a red-brown rump.
litwoo4|O|Small dark woodswallow; rocky gorges.
spohar1|O|Harrier with grey-chestnut spotted plumage and long legs; low over grasslands.
whwfai1|O|Male blue with white wings; female brown.
auspra1|O|Brown wader with very long wings; runs on bare plains.
blahon1|OB|Small black-and-white honeyeater with a curved bill.
gyfhon1|B|Plain honeyeater with a yellow-olive face and a black-and-yellow neck plume.
gyhhon1|B|Grey-headed honeyeater with a black mask and yellow plume.
litcro1|OU|Small crow with white eye; nests in towns.
paifir1|O|Red-faced finch with white-spotted black belly; spinifex hills.
sinbus6|O|Small streaked lark with rufous wings.
spibir1|O|Small brown bird with a long tail; skulks in spinifex.
ausbus1|O|Very large brown-and-white bird with long neck; struts across grasslands.
blafal1|O|Large dark falcon.
flobro1|O|Pigeon with a black-and-white face; flocks on plains.
halbab1|B|Babbler with a white throat and white brow.
oracha1|O|Male bright orange with black chin; saltbush.
plhfin1|OW|Small finch with fine barring and a deep plum forehead.
sponig1|O|Nightjar with white wing spots; red eyeshine.
broson1|O|Large brown songlark; male dark belly.
cbqthr1|B|Quail-thrush with chestnut breast band and white brow.
eabowl1|OB|Pale owl with heart-shaped white face.
grnpyg1|W|Tiny green-backed duck.
chrtho1|B|Thornbill with a chestnut rump and pale eye.
cricha1|O|Male crimson crown and breast; female paler.
inldot2|O|Plover with a black Y on the breast; gibber plains.
lotfin1|OW|Finch with a black bib, long tail and red or yellow bill.
mulpar1|B|Male green parrot with yellow forehead and red patches.
rucemu1|O|Tiny brown bird with a rufous crown and long tail; spinifex.
rusgra1|O|Grasswren with a rufous back and streaked breast; spinifex.
""")

# Outback SA
add("""
souwhi1|B|Small brown bird with a white face; feeds on the ground.
chiwed2|O|Brown bird with a short crest; chirruping call.
redthr1|B|Grey-brown with a reddish throat; superb mimic.
ciqthr1|O|Quail-thrush with a cinnamon back and black throat.
gilwhi1|B|Grey whistler; male black throat with orange chin.
ruffie2|O|Streaky rufous bird with a cocked tail; saltbush.
whbswa3|O|Swallow with a white back and white crown.
whbtre2|B|Treecreeper with a white brow; climbs trunks.
blecuc1|B|Small cuckoo with a dark eye stripe and pale rump.
chbwhi1|B|Whiteface with a chestnut breast band.
chcbab2|B|Babbler with a chestnut crown.
sosrob1|B|Grey-brown bird with a long tail; scratches mallee leaf litter.
whfhon1|B|Dark honeyeater with a white stripe across the forehead and face, and a streaky breast.
bkbkit1|OB|Large kite with black underparts and white wing windows; drops stones on emu eggs.
bluebo4|OB|Bluebonnet with a pale blue face and turquoise forehead.
boupar2|OB|Pinkish-brown parrot with blue under the tail.
chiwed1|O|Brown bird with a crest and pale belly; chiming call.
grocus1|O|Large pale grey cuckoo-shrike with barred belly; ground feeder.
nulqut1|O|Quail-thrush with chestnut back and black throat; Nullarbor.
""")

# Kimberley & Pilbara
add("""
railor7|BU|Like a Rainbow Lorikeet but with an orange-red collar on the nape and a black belly patch.
papfly1|WB|Black-and-white flycatcher with a glossy head; constantly sways tail. Near water.
ayweye3|C|Bright yellow white-eye with a white eye ring; mangroves.
manfan1|C|Grey fantail with little white in the tail; mangroves.
ruthon1|BU|Grey-brown honeyeater with a rufous throat.
yethon2|BO|Pale yellow honeyeater with a small black-and-yellow neck mark.
lecter2|C|Crested tern with a bright orange bill; smaller than Greater Crested.
dusger1|C|Plain grey-brown gerygone with a white eye; mangroves.
gubter2|CW|Pale tern with a heavy black bill; hawks over mudflats.
bktgod|WC|Large wader with a long straight bill and white wing bar.
grsplo|C|Plover with a heavy bill and long legs; rufous breast band when breeding.
norfan1|BR|Fantail with dark grey breast streaked white; perches upright.
tersan|C|Wader with a long upturned bill and orange legs; runs fast.
brbfly1|C|Glossy blue-black flycatcher; female rufous breast. Mangroves.
redkno|C|Stocky grey wader with a short bill; brick-red when breeding.
stafin1|OW|Finch with a red face covered in white spots.
brnboo|C|Dark brown seabird with white belly and yellow bill.
lesfri|C|Black seabird with long forked tail; male red throat pouch.
whbwhi2|C|Whistler with a black head and chestnut breast; mangroves.
lessap2|C|Small plover with a short bill; rufous chest band.
blchon2|B|Black-headed honeyeater with a white nape band and blue eye skin.
""")

# Top End
add("""
rubhon2|BU|Small honeyeater with grey head and a rufous breast band.
lebfly3|BC|Small flycatcher with a lemon-yellow belly; mangroves.
pieher2|WO|Slate-grey heron with white neck and dark crown.
sibbut1|BO|Black-and-white butcherbird with a silvery back.
varlor1|BO|Green lorikeet with a red cap and white eye ring.
gnbger1|BC|Small olive gerygone with grey head.
rehmyz1|C|Small black honeyeater with a red head; mangroves.
sicfri1|BU|Friarbird with a silvery crown and bill knob.
babhon1|WB|Honeyeater with a barred breast; paperbarks.
arafan1|C|Rufous fantail with a pale throat; mangroves.
cherai1|C|Large chestnut rail with grey head; mangroves.
colkin9|C|Kingfisher with blue-green back and white collar; mangroves.
manrob1|C|Grey robin with white wing bar; mangroves.
norros1|BO|Rosella with dark head, white cheeks and scaly back.
raipit1|R|Black-bodied pitta with green back and blue wing patch.
banhon1|BO|Black-and-white honeyeater with a black breast band.
beathk1|C|Huge-billed stone-curlew of beaches.
litkin1|WC|Tiny blue-and-white kingfisher.
masfin1|O|Finch with a black face mask and yellow bill.
woosan|W|Wader with spotted brown back and pale brow.
""")

# Red Centre
add("""
wesbow1|B|Bowerbird with spotted back and a lilac nape; mimic.
banwhi1|O|Whiteface with a narrow black breast band.
rebpar6|B|Pardalote with a red brow and spotted crown.
dusgra1|O|Grasswren with streaked dark brown plumage; rocky spinifex.
piehon1|O|Black-and-white honeyeater with blue eye skin.
pincoc1|BO|Pink-washed white cockatoo with a red-and-yellow crest.
litbut1|O|Small buttonquail with a pale belly; flushes from grass.
slbtho1|B|Thornbill with a grey back and streaked forehead.
gryfal1|O|Pale grey falcon with yellow legs; rare.
redgos1|B|Rufous-and-buff streaked hawk; rare.
""")
