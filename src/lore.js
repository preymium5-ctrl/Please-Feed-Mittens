/* Everything there is to read. The spoken lines are in tools/lines.py; this is what is written down. */
// Before the first morning, on black.
export const OPENING = [
  ['San Roque', 'For a month, something has walked on the ceiling of the old house by the balete tree.'],
  ['', 'The family did not call the police. They called their priest.'],
  ['', 'Father Anselmo went first. That was three weeks ago. He did not come home.'],
  ['', 'Now they have asked for you. You baptised the youngest one. They still call you Sam.'],
];
export const DAYS = [null,
  ['Monday. The family asked for a priest.', 'Seven cats. Lisa remembers six.'],
  ['Tuesday. The house next door is quiet.', 'Aling Nena’s window is broken from the outside.'],
  ['Wednesday. Someone did not come to breakfast.', 'His light was on all night.'],
  ['Thursday. The doors will not open.', 'Not with the key. Not with a prayer.'],
  ['Friday. The telephone is ringing.', 'The line was cut two days ago.'],
  ['Saturday. Two people left.', 'It leaves the priest for last.'],
  ['Sunday. Nobody will come to Mass.', 'It knows your name.']];
export const NIGHTS = [null, 'Stay inside', 'Something is on the ceiling', 'He keeps watch', 'One more hallway', 'Stay together', 'Two bullets', 'It has stopped pretending'];
// Loose papers around the house. [title, text, handwriting?]
export const PAPERS = {
  letter: ['A letter, folded twice', ['Father Sam,', 'Thank you for coming. I know what people say about families who call a priest before they call a doctor.', 'It started a month ago. Steps above whatever room we are in. When we are downstairs, they are upstairs. When we go upstairs, they are on the roof. In the morning there are marks on the ceiling, and Tesia washes them off before the children wake.', 'Father Anselmo stayed five nights. His room was empty on the sixth morning, and his shoes were still beside the bed.', 'Please do not tell the children why you are here. Tell them you came to rest.', 'Ronnie'], 1],
  paper: ['Ang Balita, page 1', ['PARISH PRIEST MISSING', 'Father Anselmo, 61, of San Roque parish has not been seen for three weeks. He was last known to be visiting a family outside the town.', 'His sister says he telephoned her once. “He only wanted to know whether we ever had a cat,” she said. “We had one. I told him its name, and he began to cry.”', 'The sacristy was locked from the inside. The parish asks for prayers.'], 0],
};
// The book: spreads of two pages. Each page is [heading, paragraphs, drawing?]
export const BOOK = [
  [['Ang Ikapito', ['THE SEVENTH', 'A book for priests. To be handed on.', '~Padre Benigno, 1898~', '~Padre Lucio, 1943~', '~Padre Anselmo~', 'Padre Sam'], null, 'cover'],
    ['What it is', ['It has no name of its own, so we name it for its place in the count. Where there are six, it is the seventh.', 'It is taller than a door and walks bent under a ceiling. It has a woman’s hair and an old man’s hands. It is always hungry, and it is patient, which is worse.', 'It eats one of a house each night, and it eats the priest last.'], 'monster']],
  [['How it hides', ['By day it wears the shape of whatever animal the house loves. It adds itself to the number, and nobody notices that the number is wrong.', 'Each dawn it puts on another coat. It eats from the bowl. It purrs. It breathes. Do not look for a sign in its fur or its food; better priests than you have wasted their week on that.'], 'cats'],
    ['How it slips', ['But the body is borrowed, and it fits badly.', 'Sometimes, when it thinks nobody is looking, it forgets how a cat is put together. A step that does not touch the floor. A neck that goes on turning. A moment too still, or too long.', 'It happens once in a while and it is over in a breath. Sit with them. Watch them walk. Be sure.']]],
  [['The rite', ['Hold the open book before the animal. Keep your eyes on it and read to the last word. If you look away, begin again.', 'The rite can be read ONCE between sunrise and sunset. The words burn the tongue, and no priest has managed them twice.', 'Read it over a true cat and the day is lost. The cat will not mind.']],
    ['The first reading', ['The first reading tears the coat off it. You will see what it is, and it will see you.', 'Run. Get out of its sight and hide. It looks for as long as it takes to say one Our Father, slowly, and then it forgets where it was.', 'By the next dawn it will have a new coat. It will also hate you.']]],
  [['The second reading', ['It did not come here. It ESCAPED.', 'What it ran from is still looking for it, and has a great many hands. Name it twice in one house and it can be seen from the other side.', 'Then the Gate opens.'], 'gate'],
    ['The Gate', ['Stand well back. Do not pray aloud. Whatever reaches out, do not take its hand.', 'It will not go quietly. It will hold on to the floor, the door and you.', 'When the doors shut, count the cats.']]],
];
// Father Anselmo's diary: one page to find each day. The first is in his bag.
export const DIARY = [null,
  ['The first night', ['Ronnie met me at the gate. A month of footsteps, he says, always above the room you are in.', 'The grandmother is away. The children laugh at all of it, except the small one, who counts the cats at breakfast and stops at six.', 'I have the book with me. I have carried it thirty years and never opened it in earnest.']],
  ['The second night', ['I asked each of them which cat came last. Each of them was certain. Each of them named a different cat.', 'I wrote the answers down so that I could compare them.', 'This morning there was one more answer on the paper. It was in my handwriting.']],
  ['The third night', ['I read the rite to the white one. It was a cat. It looked at me with pity.', 'My tongue bled until evening. I could not have said the words again if the bishop had asked.', 'So: one chance a day. I will spend tomorrow only watching.']],
  ['The fourth night', ['It uses voices. Last night my mother asked me to open the door.', 'My mother has been dead thirty years. And she always knocked.', 'I have told the family: whoever calls you from the dark, let them call.']],
  ['The fifth night', ['I was right today. It stood up. I will not draw it.', 'I lay under a bed, and it put its face to the floor and looked for me. I said one Our Father, slowly. At the Amen it had forgotten me.', 'Once more, and the Gate opens. I am not sure that I want to see what holds the door.']],
  ['The sixth morning', ['I went home to fetch holy oil. It was in the sacristy before me, asleep on my chair, wearing the coat of the cat I had as a boy.', 'It was never this house that it followed. It follows the book. It needs someone to carry it to the next door, and a door is always opened to a priest.', 'God forgive me. I brought it here myself.']],
  ['The last page', ['They have sent for somebody else. I heard them telephone. Sam. He is young; I taught him his Latin.', 'Sam: if you are reading this, do it in daylight. Do it twice. When the hands come, step back and let them work.', 'Then burn this book. Do not hand it on. I should have been the last.', 'A.']],
];
export const RITE = ['Exorcizo te…', 'omnis immunde spiritus…', 'non es numerus noster…', 'exue pellem tuam…', 'redi ad portam tuam!'];
