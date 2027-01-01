"""Every spoken line in the game: id | who | tone | Tagalog | English.  tone: n normal, s shout, w whisper/weak, f fast and scared.
Voices are made by tools/build_voices.py; to use your own recording, replace <id>.ogg in public/voice."""
LINES = """
d1a|tesia|n|Magandang umaga po, Father Sam! Salamat at dumating kayo. Ako po si Tesia.|Good morning, Father Sam! Thank you for coming. I'm Tesia.
d1b|ronnie|n|Ako po si Ronnie. Isang buwan na po kaming hindi makatulog dito, Father.|I'm Ronnie. We haven't been able to sleep here for a month, Father.
d1c|tesia|n|Ito ang mga anak namin. Si Michael, labing-walo. Si Lisa, kinse. At ang bunso, si Randy, dose anyos.|These are our kids. Michael, eighteen. Lisa, fifteen. And the youngest, Randy, twelve.
d1d|randy|n|Mano po, Father! May pitong pusa po kami! Pito!|Bless me, Father! We have seven cats! Seven!
d1e|lisa|n|Anim lang dati, 'di ba? Ay, ewan. Basta, marami.|It used to be six, right? Oh, I don't know. A lot, anyway.
d1g|roberto|n|Ako naman po si Roberto, ang tagalinis. Basbasan po ninyo ako, Father, ha?|And I'm Roberto, the cleaner. Give me your blessing, Father, will you?
d1h|tesia|n|May isa lang po akong pakiusap, Father. Huwag po ninyong hahayaang magutom ang pitong pusa.|I have only one request, Father. Please never let the seven cats go hungry.
t1_tesia1|tesia|n|Kumain na po ba kayo, Father? May sinangag at itlog po sa kusina.|Have you eaten, Father? There's garlic rice and eggs in the kitchen.
t1_ronnie1|ronnie|n|Dalawa po ang hagdan dito, Father. Isa sa harap, isa sa likod. Masasanay rin po kayo.|There are two staircases here, Father. One at the front, one at the back. You'll get used to it.
t1_ronnie2|ronnie|n|Kapag kumatok ang kapitbahay, pagpasensyahan na po ninyo, Father. Laging galit 'yon.|If the neighbor knocks, please be patient with her, Father. She is always angry.
t1_michael1|michael|n|Father, totoo po bang nakapagpalayas na kayo ng demonyo? Biro lang po.|Father, is it true you've cast out a demon before? Just kidding.
t1_lisa1|lisa|n|Ang hina po ng signal dito, Father. Para po tayong nasa ibang mundo.|The signal is so weak in here, Father. It's like being in another world.
t1_randy1|randy|n|Father, gusto po ba ninyong makita ang drowing ko? Lahat po ng pusa namin, nandoon!|Father, do you want to see my drawing? All our cats are in it!
t1_randy2|randy|n|'Yong isa, bago lang. Dumating na lang siya bigla isang gabi.|One of them is new. It just showed up one night.
t1_roberto1|roberto|n|Father, tutulong daw po kayo sa mga pinggan? Naku, nakakahiya naman po sa inyo.|Father, they say you're helping with the dishes? Oh, I'm so embarrassed.
t1_roberto2|roberto|n|Ang tagal ko na rito. Pero minsan, parang may naglalakad sa kisame.|I've been here a long time. But sometimes it sounds like something is walking on the ceiling.
n1a|nena|s|Tesia! Humarap ka nga rito! 'Yang mga pusa ninyo, gabi-gabing umiiyak sa bubong namin!|Tesia! Come face me! Those cats of yours cry on our roof every single night!
n1b|tesia|n|Pasensya na po, Aling Nena. Nasa loob po sila lagi tuwing gabi.|I'm sorry, Aling Nena. They are always inside at night.
n1c|nena|n|Nasa loob? Eh ano 'yong nakita kong gumagapang sa pader ko kagabi? Ang laki! Parang tao!|Inside? Then what did I see crawling on my wall last night? It was huge! Like a person!
n1d|ronnie|n|Baka aso lang po 'yon.|Maybe that was just a dog.
n1e|nena|s|Hindi aso 'yon! Kapag naulit pa 'yan, ipapabarangay ko kayo!|That was no dog! If it happens again, I'm reporting you to the barangay!
n1f|tesia|n|Naku, pagpasensyahan na po ninyo siya, Father. Magpahinga na po kayo mamaya.|Oh, please forgive her, Father. Do get some rest later.
e1|tesia|n|Alas-siyete na po, Father. Matulog na tayong lahat. Kapag may narinig kayo, huwag po kayong lalabas.|It's seven, Father. Let's all go to bed. If you hear something, please don't go outside.
k1a|nena|s|Sino 'yan? Sino 'yan?! Boy, may tao sa bintana!|Who's there? Who's there?! Boy, there's someone at the window!
k1b|nena|s|Diyos ko! Huwag! Huwag!|My God! No! No!
k1c|michael|f|Father, narinig po ninyo 'yon? Galing sa kapitbahay!|Father, did you hear that? It came from next door!
k1d|ronnie|s|Walang lalabas! Kandaduhan ang mga pinto!|Nobody goes outside! Lock the doors!
d2r|radio|n|Natagpuang patay kaninang madaling-araw ang isang mag-asawa sa loob ng kanilang bahay. Basag ang mga bintana. Ayon sa pulisya, may bakas ng malalaking kuko sa pader at sa kisame.|A couple was found dead in their home early this morning. The windows were broken. Police say there were marks of large claws on the wall, and on the ceiling.
d2a|tesia|w|Diyos ko. Kahapon lang, kausap pa natin si Aling Nena.|My God. We were talking to Aling Nena just yesterday.
d2b|michael|n|Hayop daw ang gumawa. Pero walang hayop na ganoon kalaki ang kuko.|They say an animal did it. But no animal has claws that big.
t2_tesia1|tesia|n|Father, sabihin po ninyo sa mga bata na hayop lang 'yon. Sa inyo po sila maniniwala.|Father, tell the children it was only an animal. They will believe you.
t2_ronnie1|ronnie|n|Nilagyan ko na ng dagdag na kandado ang pinto. Ligtas tayo rito.|I put extra locks on the door. We're safe in here.
t2_michael1|michael|n|May gasgas po sa bintana ng sala. Sa loob, Father. Nasa loob po ang gasgas.|There are scratches on the living room window. Inside, Father. The scratches are on the inside.
t2_lisa1|lisa|n|Father, sigurado po ba kayong pito ang pusa namin? Sa litrato po kasi, anim lang.|Father, are you sure we have seven cats? In the photo there are only six.
t2_randy1|randy|w|Father, pwede po bang basbasan ninyo ang kwarto ko? Doon po siya laging naglalakad.|Father, could you bless my room? That's where it always walks.
t2_roberto1|roberto|n|May mga butas po sa kisame ng labahan, Father. Kasinlaki po ng kamay ko.|There are holes in the laundry ceiling, Father. As big as my hand.
e2|randy|w|Father, pwede po bang bukas lang ang ilaw ko? May kumakaluskos po sa kisame.|Father, can my light stay on? Something is scratching on the ceiling.
k2a|randy|w|Kuting? Halika rito.|Kitty? Come here.
k2b|randy|w|Bakit... bakit nakatayo ka?|Why... why are you standing up?
f2a|randy|w|Hindi ka pusa...|You're not a cat...
d3a|tesia|s|Randy! Randy, nasaan ka? Father, nakita po ba ninyo si Randy?|Randy! Randy, where are you? Father, have you seen Randy?
d3b|ronnie|f|Wala siya sa kwarto niya. Bukas ang ilaw, pero wala siya.|He's not in his room. The light is on, but he's gone.
d3c|michael|f|Hinanap ko na sa buong ibaba. Wala rin.|I looked all over downstairs. Nothing.
d3d|lisa|w|Ito lang ang nakita ko. 'Yong tsinelas niya. Isa lang.|This is all I found. His slipper. Just one.
d3e|ronnie|n|Hanapin natin sa buong bahay. Father, tulungan po ninyo kami.|Let's search the whole house. Father, please help us.
t3_tesia1|tesia|w|Hindi po siya aalis nang hindi nagpapaalam, Father. Ipagdasal po ninyo ang anak ko.|He wouldn't leave without saying goodbye, Father. Please pray for my son.
t3_ronnie1|ronnie|n|May baril po ako sa kwarto namin, Father. Dalawa na lang ang bala. Kung may mangyari sa akin, kunin po ninyo.|I have a gun in our bedroom, Father. Only two bullets left. If something happens to me, take it.
t3_michael1|michael|n|Kagabi, narinig ko si Randy. May kausap siyang pusa.|Last night I heard Randy. He was talking to a cat.
t3_lisa1|lisa|w|Hindi ako makatulog. Parang may nakadikit sa pader sa labas ng kwarto ko.|I can't sleep. It's like something is stuck to the wall outside my room.
t3_roberto1|roberto|n|Father, may dugo po sa ilalim ng hagdan. Huwag po muna ninyong sabihin kay Ma'am.|Father, there's blood under the stairs. Please don't tell Ma'am yet.
e3|ronnie|n|Ako po ang magbabantay ngayong gabi, Father. Kung ano man 'yon, dadaan muna sa akin.|I'll keep watch tonight, Father. Whatever it is, it goes through me first.
k3a|ronnie|s|Lumabas ka diyan! Ibalik mo ang anak ko!|Come out of there! Give me back my son!
k3b|it_randy|w|Papa... nandito ako sa taas...|Papa... I'm up here...
k3c|ronnie|w|Randy? Anak?|Randy? Son?
k3d|tesia|s|Ronnie? Ronnie! Ronnie!|Ronnie? Ronnie! Ronnie!
f3a|ronnie|w|May tumutulo...|Something is dripping...
d4a|tesia|w|Wala na si Ronnie. Dugo lang ang naiwan niya. Dugo lang.|Ronnie is gone. All he left was blood. Only blood.
d4b|lisa|f|Bakit hindi pa tayo umaalis dito?|Why haven't we left this place yet?
d4c|michael|f|Ayaw bumukas ng mga pinto. Lahat. Kahit may susi ako. Putol din ang telepono.|The doors won't open. None of them. Even with the key. The phone is dead too.
d4d|roberto|n|Father, lilinisin ko po ang dugo sa taas. Samahan po ninyo ako. Natatakot akong mag-isa.|Father, I'm going to clean up the blood upstairs. Please come with me. I'm afraid to be alone.
t4_tesia1|tesia|w|Napakain na po ba ninyo ang mga pusa, Father? Kailangan nilang kumain. Kailangan.|Have you fed the cats, Father? They need to eat. They need to.
t4_michael1|michael|n|Nagpapanggap po siya, Father. Sa araw, isa siya sa mga pusa. Iba-iba ang kulay niya araw-araw.|It's pretending, Father. In the daytime it's one of the cats. A different color every day.
t4_lisa1|lisa|w|Kapag gabi, Father, huwag po kayong tatakbo sa dulo ng pasilyo. Magtago po kayo agad.|At night, Father, don't run to the end of the corridor. Hide right away.
t4_roberto1|roberto|n|Pagkatapos nito, uuwi na po ako sa probinsya. Pero pakinggan po muna ninyo ang kumpisal ko, Father.|After this I'm going home to the province. But first, please hear my confession, Father.
e4|roberto|n|Tatapusin ko lang po itong pasilyo, Father. Tapos sabay na po tayong kumain, ha?|Let me just finish this corridor, Father. Then we'll eat together, okay?
d5a|michael|w|Pati si Kuya Roberto... Father, ano po ba talaga ang nandito?|Even Roberto... Father, what is really in here?
d5b|tesia|w|Isa sa mga pusa. Alam ko na. Isa sa kanila.|One of the cats. I know it now. It's one of them.
t5_tesia1|tesia|w|Hinihintay ko lang na tumunog ang telepono. Baka si Nanay.|I'm just waiting for the phone to ring. It might be my mother.
t5_michael1|michael|n|Kapag dumating siya mamaya, Father, ako po ang haharap. Ilayo po ninyo si Lisa.|When it comes tonight, Father, I'll face it. Please get Lisa away.
t5_lisa1|lisa|w|Tatlo na lang po kaming natira. Tatlo na lang, Father.|There are only three of us left. Only three, Father.
p5b|lola|w|Pito? Father... anim lang po ang pusa namin.|Seven? Father... we only have six cats.
p5c|lola|w|Wala kaming ikapitong pusa. Wala kaming pusang ganyan.|We don't have a seventh cat. We don't have a cat like that.
p5d|lola|w|Huwag po ninyong titingnan sa mata, Father. Huwag po ninyong... pakainin...|Don't look it in the eyes, Father. Don't... feed it...
e5|tesia|n|Michael, Lisa, dito lang kayo sa tabi ko. Father, ipagdasal po ninyo kami.|Michael, Lisa, stay right beside me. Father, pray for us.
k5a|michael|s|Ma! Nasa kisame! Nasa kisame siya!|Mom! The ceiling! It's on the ceiling!
k5b|tesia|s|Lisa, takbo! Takbo!|Lisa, run! Run!
k5c|michael|s|Dito ka tumingin, halimaw! Dito!|Look at me, monster! Over here!
f5a|tesia|s|Michael! Anak ko!|Michael! My son!
f5b|tesia|f|Huwag... huwag! Lisa, huwag kang lalabas!|No... no! Lisa, don't come out!
d6a|lisa|w|Wala na po sila, Father. Wala na si Mama. Wala na si Kuya.|They're gone, Father. Mama is gone. My brother is gone.
d6b|lisa|w|Nagtago ako sa ilalim ng kama. Dumaan siya sa harap ko. Boses ni Mama ang gamit niya.|I hid under the bed. It walked right past me. It was using Mama's voice.
d6c|lisa|n|Sabi ni Papa, may baril sa kwarto nila. Dalawa ang bala. Kunin po ninyo, Father. Pakiusap.|Papa said there's a gun in their bedroom. Two bullets. Please get it, Father. I beg you.
t6_lisa1|lisa|w|Hindi po siya mamamatay sa baril, Father. Pero mapapatigil ninyo siya. Limang segundo lang.|The gun won't kill it, Father. But you can stop it. Only for five seconds.
t6_lisa2|lisa|w|Sabi po ni Father Anselmo, dalawang beses dapat basahan ng dasal. Habang pusa pa siya.|Father Anselmo said the prayer has to be read over it twice. While it's still a cat.
e6|lisa|w|Magtatago po ako. Huwag ninyong bubuksan ang pinto kahit marinig ninyo ang boses ko. Hindi po ako 'yon.|I'm going to hide. Don't open the door even if you hear my voice. It won't be me.
k6a|it_lisa|w|Father... ako po 'to. Buksan po ninyo ang pinto...|Father... it's me. Open the door...
f6a|it_tesia|w|Lisa... anak... buksan mo ang pinto...|Lisa... my child... open the door...
f6b|lisa|w|Ma? Ikaw ba 'yan?|Mom? Is that you?
f6c|it_tesia|w|Oo, anak. Halika na rito.|Yes, my child. Come here now.
d7a|it|w|Magandang umaga, Father. Ikaw na lang.|Good morning, Father. Only you now.
d7b|it|w|Pakainin mo ako.|Feed me.
e7|it|w|Tapos na ang misa, Father.|The Mass is over, Father.
i_nena|it_nena|w|Tesia... papasukin mo ako...|Tesia... let me in...
i_randy|it_randy|w|Father... laro po tayo... nandito po ako sa taas...|Father... let's play... I'm up here...
i_ronnie|it_ronnie|w|Father... halikayo po rito... may ipapakita po ako...|Father... come here... I want to show you something...
i_roberto|it_roberto|w|Father... tulungan po ninyo ako... nasaan po ang mga paa ko...|Father... help me... where are my legs...
i_tesia|it_tesia|w|Father... pakainin po ninyo ang pusa...|Father... feed the cat...
i_sam|it|w|Naririnig kita...|I can hear you...
i_seek|it|w|Nasaan ka...|Where are you...
r_tesia|tesia|s|Father?! Pusa po namin 'yan! Bakit po ninyo dinadasalan?!|Father?! That's our cat! Why are you praying over it?!
r_ronnie|ronnie|s|Father! Dumudugo po ang bibig ninyo!|Father! Your mouth is bleeding!
r_michael|michael|n|Hindi po 'yan, Father. Totoong pusa po 'yan.|Not that one, Father. That's a real cat.
r_lisa|lisa|n|Kawawa naman po! Hindi siya 'yon, Father!|Poor thing! That's not it, Father!
r_randy|randy|n|Father, anong salita po 'yon? Natakot po 'yong pusa!|Father, what language was that? You scared the cat!
r_roberto|roberto|n|Naku, tumakbo! Tuloy, takot na takot.|Oh no, it ran! Now it's terrified.
x_run1|michael|s|Siya 'yon! Takbo, Father! Magtago po kayo!|That's it! Run, Father! Hide!
x_run2|tesia|s|Takbo! Takbo po, Father!|Run! Run, Father!
x_run3|lisa|s|Magtago na po kayo, bilis!|Hide, hurry!
z_tesia|tesia|w|Tapos na po ba? Father... tapos na po ba talaga?|Is it over? Father... is it really over?
z_lisa|lisa|w|Umaga na po, Father. Umaga na.|It's morning, Father. It's morning.
z_lola|lola|w|Hello, Father Sam? Kumusta po ang mga pusa? Pito pa rin po ba?|Hello, Father Sam? How are the cats? Are there still seven?
"""
LINES = [l.split('|') for l in LINES.strip().splitlines()]
