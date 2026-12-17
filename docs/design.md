# How Normox is made

## Why not rules

Whether "5" is "п'ять", "п'яти", "п'ятьма", "п'ятий" or "п'ятого" depends on the sentence. Hand-written rules cover the
common cases of one language; 70 languages would need 70 sets of them. Here a language is data: Unicode's tables plus a
short file of additions.

## Why not a model that writes the answer

A model that writes text sometimes writes another number. This one only picks from options that all say the right number,
so the worst mistake is a wrong case or gender.

## The pieces

| File | What it does |
| --- | --- |
| `tables.py` | CLDR's XML into `languages/<code>/cldr.json` |
| `language.py` | every way to say a number, with or without a unit |
| `corpus.py` | training pairs from real text |
| `pack.py` | pairs into arrays, arrays into batches |
| `model.py` | Normox itself |
| `text.py` | finds the places in a text and puts the words in |
| `score.py` | the test sentences and the real sentences kept apart |
| `run.py`, `server.py`, `worker.py` | training on one or several PCs |
| `page/index.html` | the training page |

Normox reads the letters of the sentence once (2 transformer layers, width 256) and the letters of each option with a
small convolution network. The score of an option is the dot product of the two. Options are read as letters, so a new
unit or a new language needs no change in the model.

## Training pairs

- Digits appear in the pairs about as often as people write them in the same place. Otherwise the model learns that
  "1 раз" is common because "один раз" is.
- A number is swapped for another only where grammar leaves exactly one way to say it.
- The writer's own digits teach too: in "у 2014 році" the word "році" gives the case of the number.
- Sometimes that word goes after it has given the case: "у 2014 році" becomes "у 2014", "о сьомій годині" becomes "о 7:00".
- Two numbers that share a noun share its form: "2-3 години", "між 1939 і 1945 роками".
- "One" is often a pronoun ("один до одного"), so it becomes "1" only before words that mostly follow a one.

## Training on several PCs

A round takes 5 seconds. Every PC starts it with the same weights, trains alone, and sends its weights back; the new
weights are the average, weighted by how much each PC trained. The card does not wait for the network: it goes on
while the weights travel, and those steps are added to the average when it arrives. Sending gradients at every step
would need a much faster network than a home has, and the same library on every card. A PC that does not answer is
left out of the round. Work that arrives late is not lost, it goes with the next round, and a PC with a slow network
sends earlier.

With `--share` anyone in the local network can open the page, which only shows things. To train, a PC needs the secret
word that is made new for each run. Nothing is encrypted, so use `--share` only in your own network.

## Results for Ukrainian

The test sentences were written for this project. The 3,000 real sentences come from text that was not used in training,
and count as right only if every word matches the writer's.

| | Trained on | Test sentences | Real sentences |
| --- | --- | --- | --- |
| First version | RTX 4070, 35 minutes | 100 of 110 | 88.3 % |
| This version | RTX 4070 and RX 9070 XT, 27 minutes | 100 of 110 | 88.5 % |

In the second run the RX 9070 XT joined after 13 minutes. With both cards the training is twice as fast as with the RTX
4070 alone.

Many of the remaining sentences have two right answers: "1 пара, яка перевірена часом" can be "одна" or "перша".
Known weak points: times after a preposition ("з 9:00"), and ranges where only the second number shows the form.
