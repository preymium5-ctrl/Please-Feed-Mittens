"""Every spoken line in the game: id | who | tone | Tagalog | English.  tone: n normal, s shout, w whisper/weak, f fast and scared.
Voices are made by tools/build_voices.py; to use your own recording, replace <id>.ogg in public/voice."""
LINES = """
d1a|tesia|n|Magandang umaga, Sam! Salamat at dumating ka. Ako si Tesia.|Good morning, Sam! Thank you for coming. I'm Tesia.
d1b|ronnie|n|Ako si Ronnie. Malaki ang bahay namin, kaya kailangan talaga namin ng tulong.|I'm Ronnie. Our house is big, so we really need the help.
d1c|tesia|n|Ito ang mga anak namin. Si Michael, labing-walo. Si Lisa, kinse. At ang bunso, si Randy, dose anyos.|These are our kids. Michael, eighteen. Lisa, fifteen. And the youngest, Randy, twelve.
d1d|randy|n|Hi po! May pitong pusa kami! Pito!|Hi! We have seven cats! Seven!
d1e|lisa|n|Anim lang dati, 'di ba? Ay, ewan. Basta, marami.|It used to be six, right? Oh, I don't know. A lot, anyway.
d1f|michael|n|May bat ako diyan sa tabi ng pinto. Panlaban sa magnanakaw. Gamitin mo kung kailangan.|My bat is there by the door. For burglars. Use it if you need to.
d1g|roberto|n|Ako naman si Roberto, ang tagalinis. Tulungan tayo dito, ha?|And I'm Roberto, the cleaner. We'll help each other out here, okay?
d1h|tesia|n|Una sa lahat, pakainin mo ang pitong pusa. Huwag na huwag mong kalilimutan 'yan.|First of all, feed the seven cats. Never, ever forget that.
t1_tesia1|tesia|n|Kumain ka na ba? May sinangag at itlog sa kusina.|Have you eaten? There's garlic rice and eggs in the kitchen.
t1_tesia2|tesia|n|Mabait ang mga pusa namin. Kahit alin, pwede mong himasin.|Our cats are sweet. You can pet any of them.
t1_ronnie1|ronnie|n|Dalawang hagdan ang bahay na ito. Isa sa harap, isa sa likod. Masanay ka rin.|This house has two staircases, one at the front, one at the back. You'll get used to it.
t1_ronnie2|ronnie|n|Kapag kumatok ang kapitbahay, pagpasensyahan mo na. Laging galit 'yon.|If the neighbor knocks, be patient. She is always angry.
t1_michael1|michael|n|Naglalaro ka ba ng basketball? Sayang, wala kaming ring dito.|Do you play basketball? Too bad we don't have a hoop here.
t1_lisa1|lisa|n|Ang hina ng signal dito sa loob. Para kang nasa ibang mundo.|The signal is so weak in here. It's like being in another world.
t1_randy1|randy|n|Gusto mo makita ang drowing ko? Lahat ng pusa namin, nandoon!|Do you want to see my drawing? All our cats are in it!
t1_randy2|randy|n|'Yong isa, bago lang. Dumating na lang siya bigla isang gabi.|One of them is new. It just showed up one night.
t1_roberto1|roberto|n|Ako na sa sahig, ikaw na sa mga pinggan. Mabilis lang 'to.|I'll take the floors, you take the dishes. This will be quick.
t1_roberto2|roberto|n|Ang tagal ko na rito. Pero minsan, parang may naglalakad sa kisame.|I've been here a long time. But sometimes it sounds like something is walking on the ceiling.
n1a|nena|s|Tesia! Humarap ka nga rito! 'Yang mga pusa ninyo, gabi-gabing umiiyak sa bubong namin!|Tesia! Come face me! Those cats of yours cry on our roof every single night!
n1b|tesia|n|Pasensya na po, Aling Nena. Nasa loob po sila lagi tuwing gabi.|I'm sorry, Aling Nena. They are always inside at night.
n1c|nena|n|Nasa loob? Eh ano 'yong nakita kong gumagapang sa pader ko kagabi? Ang laki! Parang tao!|Inside? Then what did I see crawling on my wall last night? It was huge! Like a person!
n1d|ronnie|n|Baka aso lang po 'yon.|Maybe that was just a dog.
n1e|nena|s|Hindi aso 'yon! Kapag naulit pa 'yan, ipapabarangay ko kayo!|That was no dog! If it happens again, I'm reporting you to the barangay!
n1f|tesia|n|Naku, pagpasensyahan mo na siya, Sam. Magpahinga ka na mamaya, ha?|Oh, please forgive her, Sam. Get some rest later, okay?
e1|tesia|n|Alas-siyete na. Matulog na tayong lahat. Kapag may narinig ka, huwag kang lalabas.|It's seven. Everyone to bed. If you hear something, don't go outside.
k1a|nena|s|Sino 'yan? Sino 'yan?! Boy, may tao sa bintana!|Who's there? Who's there?! Boy, there's someone at the window!
k1b|nena|s|Diyos ko! Huwag! Huwag!|My God! No! No!
k1c|michael|f|Narinig mo 'yon? Galing sa kapitbahay!|Did you hear that? It came from next door!
k1d|ronnie|s|Walang lalabas! Kandaduhan ang mga pinto!|Nobody goes outside! Lock the doors!
d2r|radio|n|Natagpuang patay kaninang madaling-araw ang isang mag-asawa sa loob ng kanilang bahay. Basag ang mga bintana. Ayon sa pulisya, may bakas ng malalaking kuko sa pader at sa kisame.|A couple was found dead in their home early this morning. The windows were broken. Police say there were marks of large claws on the wall, and on the ceiling.
d2a|tesia|w|Diyos ko. Kahapon lang, kausap pa natin si Aling Nena.|My God. We were talking to Aling Nena just yesterday.
d2b|michael|n|Hayop daw ang gumawa. Pero walang hayop na ganoon kalaki ang kuko.|They say an animal did it. But no animal has claws that big.
d2c|randy|w|Sam, may sasabihin ako. 'Yong isang pusa, hindi kumakain. Nakatingin lang siya sa akin buong gabi.|Sam, I have to tell you something. One of the cats doesn't eat. It just stared at me all night.
d2d|ronnie|n|Randy, tama na 'yan. Kumain ka na.|Randy, enough of that. Eat your food.
t2_tesia1|tesia|n|Huwag mong takutin ang mga bata. Hayop lang daw 'yon.|Don't scare the kids. They said it was just an animal.
t2_ronnie1|ronnie|n|Nilagyan ko na ng dagdag na kandado ang pinto. Ligtas tayo rito.|I put extra locks on the door. We're safe in here.
t2_michael1|michael|n|May gasgas sa bintana ng sala. Sa loob, Sam. Nasa loob ang gasgas.|There are scratches on the living room window. Inside, Sam. The scratches are on the inside.
t2_lisa1|lisa|n|Sigurado ka bang pito ang pusa natin? Kasi sa litrato, anim lang.|Are you sure we have seven cats? Because in the photo there are only six.
t2_randy1|randy|w|Hindi siya humihinga, Sam. Hinawakan ko 'yong tiyan niya. Malamig. Hindi rin siya nag-uurr.|It doesn't breathe, Sam. I touched its belly. It was cold. It doesn't purr either.
t2_randy2|randy|w|Paluin mo siya ng bat ni Kuya. Doon mo makikita kung sino talaga siya.|Hit it with my brother's bat. Then you'll see what it really is.
t2_roberto1|roberto|n|May mga butas sa kisame ng labahan. Kasinlaki ng kamay ko.|There are holes in the laundry ceiling. As big as my hand.
e2|randy|w|Sam, pwede bang bukas lang ang ilaw ko? May kumakaluskos sa kisame.|Sam, can my light stay on? Something is scratching on the ceiling.
k2a|randy|w|Kuting? Halika rito.|Kitty? Come here.
k2b|randy|w|Bakit... bakit nakatayo ka?|Why... why are you standing up?
f2a|randy|w|Hindi ka pusa...|You're not a cat...
d3a|tesia|s|Randy! Randy, nasaan ka? Sam, nakita mo ba si Randy?|Randy! Randy, where are you? Sam, have you seen Randy?
d3b|ronnie|f|Wala siya sa kwarto niya. Bukas ang ilaw, pero wala siya.|He's not in his room. The light is on, but he's gone.
d3c|michael|f|Hinanap ko na sa buong ibaba. Wala rin.|I looked all over downstairs. Nothing.
d3d|lisa|w|Ito lang ang nakita ko. 'Yong tsinelas niya. Isa lang.|This is all I found. His slipper. Just one.
d3e|ronnie|n|Hanapin natin sa buong bahay. Sam, tulungan mo kami.|Let's search the whole house. Sam, help us.
t3_tesia1|tesia|w|Hindi siya aalis nang hindi nagpapaalam. Hindi ganoon ang anak ko.|He wouldn't leave without saying goodbye. My son isn't like that.
t3_ronnie1|ronnie|n|May baril ako sa kwarto namin. Dalawa na lang ang bala. Kung may mangyari sa akin, kunin mo.|I have a gun in our bedroom. Only two bullets left. If something happens to me, take it.
t3_michael1|michael|n|Kagabi, narinig ko si Randy. May kausap siyang pusa.|Last night I heard Randy. He was talking to a cat.
t3_lisa1|lisa|w|Hindi ako makatulog. Parang may nakadikit sa pader sa labas ng kwarto ko.|I can't sleep. It's like something is stuck to the wall outside my room.
t3_roberto1|roberto|n|May dugo sa ilalim ng hagdan. Kaunti lang. Huwag mo munang sabihin kay Ma'am.|There's blood under the stairs. Just a little. Don't tell Ma'am yet.
e3|ronnie|n|Ako ang magbabantay ngayong gabi. Kung ano man 'yon, dadaan muna sa akin.|I'll keep watch tonight. Whatever it is, it goes through me first.
k3a|ronnie|s|Lumabas ka diyan! Ibalik mo ang anak ko!|Come out of there! Give me back my son!
k3b|it_randy|w|Papa... nandito ako sa taas...|Papa... I'm up here...
k3c|ronnie|w|Randy? Anak?|Randy? Son?
k3d|tesia|s|Ronnie? Ronnie! Ronnie!|Ronnie? Ronnie! Ronnie!
f3a|ronnie|w|May tumutulo...|Something is dripping...
d4a|tesia|w|Wala na si Ronnie. Dugo lang ang naiwan niya. Dugo lang.|Ronnie is gone. All he left was blood. Only blood.
d4b|lisa|f|Bakit hindi pa tayo umaalis dito?|Why haven't we left this place yet?
d4c|michael|f|Ayaw bumukas ng mga pinto. Lahat. Kahit may susi ako. Putol din ang telepono.|The doors won't open. None of them. Even with the key. The phone is dead too.
d4d|roberto|n|Sam, tulungan mo akong linisin ang dugo sa taas. Ayokong makita pa ng mga bata.|Sam, help me clean up the blood upstairs. I don't want the kids to see it.
t4_tesia1|tesia|w|Pinakain mo ba ang mga pusa? Kailangan nilang kumain. Kailangan.|Did you feed the cats? They need to eat. They need to.
t4_michael1|michael|n|Nagpapanggap siya, Sam. Sa araw, isa siya sa mga pusa. Iba-iba ang kulay niya araw-araw.|It's pretending, Sam. In the daytime it's one of the cats. A different color every day.
t4_lisa1|lisa|w|Kapag gabi, huwag kang tatakbo sa dulo ng pasilyo. Magtago ka agad.|At night, don't run to the end of the corridor. Hide right away.
t4_roberto1|roberto|n|Pagkatapos nito, uuwi na ako sa probinsya. Sumama ka na lang sa akin.|After this I'm going home to the province. You should come with me.
e4|roberto|n|Tapusin ko lang itong pasilyo, tapos sabay tayong kumain, ha?|Let me just finish this corridor, then we'll eat together, okay?
d5a|michael|w|Pati si Kuya Roberto... Sam, ano ba talaga ang nandito?|Even Roberto... Sam, what is really in here?
d5b|tesia|w|Isa sa mga pusa. Alam ko na. Isa sa kanila.|One of the cats. I know it now. It's one of them.
t5_tesia1|tesia|w|Hinihintay ko lang na tumunog ang telepono. Baka si Nanay.|I'm just waiting for the phone to ring. It might be my mother.
t5_michael1|michael|n|Kapag dumating siya mamaya, ako ang haharap. Ilayo mo si Lisa.|When it comes tonight, I'll face it. Get Lisa away.
t5_lisa1|lisa|w|Tatlo na lang kaming natira. Tatlo na lang, Sam.|There are only three of us left. Only three, Sam.
p5a|lola|n|Hello? Tesia? Ay, ikaw pala ang bagong tagapag-alaga. Kumusta ang mga pusa ko?|Hello? Tesia? Oh, you must be the new sitter. How are my cats?
p5b|lola|w|Pito? Anak... anim lang ang pusa namin.|Seven? Dear... we only have six cats.
p5c|lola|w|Wala kaming ikapitong pusa. Wala kaming pusang ganyan.|We don't have a seventh cat. We don't have a cat like that.
p5d|lola|w|Huwag mong titingnan sa mata. Huwag mong... pakainin...|Don't look it in the eyes. Don't... feed it...
e5|tesia|n|Michael, Lisa, dito lang kayo sa tabi ko. Walang maghihiwalay.|Michael, Lisa, stay right beside me. Nobody splits up.
k5a|michael|s|Ma! Nasa kisame! Nasa kisame siya!|Mom! The ceiling! It's on the ceiling!
k5b|tesia|s|Lisa, takbo! Takbo!|Lisa, run! Run!
k5c|michael|s|Dito ka tumingin, halimaw! Dito!|Look at me, monster! Over here!
f5a|tesia|s|Michael! Anak ko!|Michael! My son!
f5b|tesia|f|Huwag... huwag! Lisa, huwag kang lalabas!|No... no! Lisa, don't come out!
d6a|lisa|w|Wala na sila, Sam. Wala na si Mama. Wala na si Kuya.|They're gone, Sam. Mama is gone. My brother is gone.
d6b|lisa|w|Nagtago ako sa ilalim ng kama. Dumaan siya sa harap ko. Boses ni Mama ang gamit niya.|I hid under the bed. It walked right past me. It was using Mama's voice.
d6c|lisa|n|Sabi ni Papa, may baril sa kwarto nila. Dalawa ang bala. Kunin mo, Sam. Pakiusap.|Papa said there's a gun in their bedroom. Two bullets. Get it, Sam. Please.
t6_lisa1|lisa|w|Hindi siya mamamatay sa baril. Pero mapapatigil mo siya. Limang segundo lang.|The gun won't kill it. But you can stop it. Only for five seconds.
t6_lisa2|lisa|w|Kung mahanap mo siya nang dalawang beses habang pusa pa siya, matatapos na 'to.|If you find it twice while it's still a cat, this will be over.
e6|lisa|w|Magtatago ako. Huwag mong bubuksan ang pinto kahit marinig mo ang boses ko. Hindi ako 'yon.|I'm going to hide. Don't open the door even if you hear my voice. It won't be me.
k6a|it_lisa|w|Sam... ako 'to. Buksan mo ang pinto...|Sam... it's me. Open the door...
f6a|it_tesia|w|Lisa... anak... buksan mo ang pinto...|Lisa... my child... open the door...
f6b|lisa|w|Ma? Ikaw ba 'yan?|Mom? Is that you?
f6c|it_tesia|w|Oo, anak. Halika na rito.|Yes, my child. Come here now.
d7a|it|w|Magandang umaga, Sam. Ikaw na lang.|Good morning, Sam. Only you now.
d7b|it|w|Pakainin mo ako.|Feed me.
e7|it|w|Tapos na ang laro, Sam.|The game is over, Sam.
i_nena|it_nena|w|Tesia... papasukin mo ako...|Tesia... let me in...
i_randy|it_randy|w|Sam... laro tayo... nandito ako sa taas...|Sam... let's play... I'm up here...
i_ronnie|it_ronnie|w|Sam... halika rito... may ipapakita ako...|Sam... come here... I want to show you something...
i_roberto|it_roberto|w|Sam... tulungan mo ako... nasaan ang mga paa ko...|Sam... help me... where are my legs...
i_tesia|it_tesia|w|Sam... pakainin mo ang pusa...|Sam... feed the cat...
i_sam|it|w|Naririnig kita...|I can hear you...
i_seek|it|w|Nasaan ka...|Where are you...
r_tesia|tesia|s|Sam! Bakit mo pinapalo ang pusa?!|Sam! Why are you hitting the cat?!
r_ronnie|ronnie|s|Hoy! Tigilan mo 'yan!|Hey! Stop that!
r_michael|michael|n|Hindi 'yan, Sam. Totoong pusa 'yan.|Not that one, Sam. That's a real cat.
r_lisa|lisa|n|Kawawa naman! Hindi siya 'yon!|Poor thing! That's not it!
r_randy|randy|n|Hindi 'yan! 'Yong isa, 'yong hindi kumakain!|Not that one! The other one, the one that doesn't eat!
r_roberto|roberto|n|Naku, tumakbo! Tuloy, takot na takot.|Oh no, it ran! Now it's terrified.
x_run1|michael|s|Siya 'yon! Takbo, Sam! Magtago ka!|That's it! Run, Sam! Hide!
x_run2|tesia|s|Takbo! Takbo, Sam!|Run! Run, Sam!
x_run3|lisa|s|Magtago ka na, bilis!|Hide, hurry!
z_tesia|tesia|w|Tapos na ba? Sam... tapos na ba talaga?|Is it over? Sam... is it really over?
z_lisa|lisa|w|Umaga na, Sam. Umaga na.|It's morning, Sam. It's morning.
z_radio|radio|n|Isang tagapag-alaga ang natagpuang buhay matapos ang pitong gabi sa loob ng bahay. Wala nang iba. Ayon sa kanya, pusa ang may gawa.|A cat sitter was found alive after seven nights inside the house. There was no one else. The sitter says a cat did it.
z_lola|lola|w|Hello, Sam? Kumusta ang mga pusa? Pito pa rin ba?|Hello, Sam? How are the cats? Are there still seven?
"""
LINES = [l.split('|') for l in LINES.strip().splitlines()]
