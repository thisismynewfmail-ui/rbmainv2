/* LOUD! -- the sixteen songs, one a street, all written for this game.

   They are kept in shorthand because two things read them: the band
   (loud/band.js makes a PK.Sound song of one) and the chart maker, which
   needs to know what the tune does, bar by bar, to decide what comes down
   the road.

     key    the key note, then the scale it leans on
     bpm    quarter notes a minute (dotted quarters in 6/8 and 12/8)
     swing  where the second of a pair falls: 50 is straight, 64 a proper lilt
     phrase bars in one phrase: two houses, one for each thumb
     lift   semitones the last chorus goes up if the big sleeper wakes
     form   the sections in order, a letter and its bars; A8 is eight bars of
            A.  in, solo and end are what they say.  Letters with no tune of
            their own (H, K, W) belong to a street's rule, and so do the marks
            x (the last beat four times over) and z (silence, then a slam)
     band   tune, crowd, second tune, chords, bass | when the chords play
            ('snare' is with the snare drum) | kick, snare and hat
     A lead, A chords ...   bars between | lines.  A number is a step of the
            MAJOR scale on the key note, whatever the scale; b and # bend it,
            ' is an octave up and , an octave down.  Then its length: w h q e
            s for whole, half, quarter, eighth, sixteenth, . for half as much
            again.  - is a rest.  A chord is a number and a flavour: 6:m, 5:7
     bass   the same, but R is the root of the chord and 8 its octave
     drums  a letter a sixteenth (an eighth in 12/8): x hit, X accent; K kick,
            S snare, H hat                                                   */
(function (global) {
  'use strict';
  var L = global.PK.LOUD = global.PK.LOUD || {};

  L.SONGS = {
    one_to_seven: [
      "title Rise and Shine-ish",
      "key C major | bpm 108 | 4/4 | swing 50 | phrase 2 | lift +2",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band glock ooh flute accordion tuba | snare | kick_soft snare_march triangle_mute",
      "A chords | 1 | 4 | 1 | 5 | 1 | 4 | 5 | 1 |",
      "A lead | 3e 1e 3e 1e 5h | 4e 1e 4e 1e 6h | 5e 3e 5e 3e 1'h | 7q 6q 5q 2q | 3e 1e 3e 1e 5h | 6e 4e 6e 4e 1'h | 7q 5q 4e 3e 2q | 1h -h |",
      "B chords | 1 5 | 1 | 4 1 | 6:m | 2:m 5 | 1 4 | 5 | 1 |",
      "B lead | 5e 5e 1'q 7e 5e 6q | 5h -h | 4e 4e 6q 5e 3e 4q | 3h -h | 2e 2e 5q 4e 2e 3q | 1e 2e 3e 5e 1'q 6q | 5q 4e 3e 2q 7,q | 1h. -q |",
      "C chords | 6:m | 4 | 2:m | 5 |",
      "C lead | 3e 1e 6,e 1e 3h | 4e 1e 6,e 1e 4h | 4e 2e 6,e 2e 4h | 5e 2e 7,e 2e 5h |",
      "bass A Rq 5,q Rq 5,q | B Rq Re Re 5,q 5,e 5,e | C Rh 5,h",
      "drums A K x...x...x...x... S ..x...x...x.x.x. H ................ | B K x...x.x.x...x... S ....x..x....x.xx H x.x.x.x.x.x.x.x. | C K x.......x....... S x.x.x.x.x.x.xxxx H ................"
    ],
    giants_tummy: [
      "title Mind the Button",
      "key F major | bpm 96 | 3/4 | swing 50 | phrase 2 | lift +2",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band musicbox ooh celesta accordion tuba | ....x...x... | kick_soft snare_brush triangle_mute",
      "A chords | 1 | 4 | 1 | 5 | 6:m | 4 | 5 | 1 |",
      "A lead | 5h 3q | 6h. | 5h 1q | 2h. | 3h 1q | 4h 6q | 5q 4q 2q | 1h. |",
      "B chords | 1 | 1 | 5:7 | 1 | 2:m | 4 | 5:7 | 1 |",
      "B lead | 1q 3q 5q | 1'h. | 7q 5q 4q | 3h. | 2q 4q 6q | 1'h. | 7q 4q 2q | 1h. |",
      "C chords | 6:m | 2:m | 4 | 5 |",
      "C lead | 3q 1q 6,q | 4h. | 6q 4q 1q | 5h. |",
      "bass A Rq 5q 5q | B Rq 5q 5q | C Rh.",
      "drums A K x........... S ............ H ....x...x... | B K x........... S ....x...x... H x.x.x.x.x.x. | C K ............ S ............ H x...x...x..."
    ],
    cuckoo_corner: [
      "title Strike the Hour",
      "key G major | bpm 120 | 4/4 | swing 50 | phrase 2 | lift +2",
      "form in2 A8 H2 B8 A4 C4 H2 solo2 B12 end2",
      "band accordion choir clarinet accordion tuba | ..x...x...x...x. | kick_soft snare_tight block_hi",
      "A chords | 1 | 1 | 2:m | 2:m | 5 | 5 | 1 5 | 1 |",
      "A lead | 1e 2e 3e 4e 5q 3q | 5q 3q 5q 3q | 2e 3e 4e 5e 6q 4q | 6q 4q 6q 4q | 2e 4e 5e 6e 7q 5q | 7q 5q 7q 5q | 1'e 7e 6e 5e 4e 3e 2e 7,e | 1h -h |",
      "B chords | 1 | 5 | 5:7 | 1 | 1 | 4 | 5 | 1 |",
      "B lead | 5q 1'e 5e 3'q 1'q | 2'e 1'e 7e 6e 5h | 4q 7e 4e 2'q 7q | 1'e 7e 6e 5e 3h | 5q 1'e 5e 3'q 1'q | 4'q 3'e 2'e 1'q 6q | 5q 7q 2'e 1'e 7e 2'e | 1'h -h |",
      "C chords | 4 | 1 | 5 | 1 |",
      "C lead | 6e 4e 6e 4e 1'q 6q | 5e 3e 5e 3e 1'q 5q | 4e 2e 4e 2e 7q 5q | 1'q 5q 3q 1q |",
      "bass A Rq -q 5,q -q | B Rq 5,q Rq 5,q | C Rh 5,h",
      "drums A K x.......x....... S ....x.......x... H ................ | B K x...x...x...x... S ..x...x...x...x. H ..x...x...x...x. | C K x............... S ............x.x. H x...x...x...x..."
    ],
    second_shelf: [
      "title Cold Cuts",
      "key D dorian | bpm 100 | 4/4 | swing 56 | phrase 2 | lift +1",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band vibes ooh kalimba epiano upright | snare | kick snap shaker",
      "A chords | 1:m7 | 1:m7 | 1:m7 | 4 1:m7 | 1:m7 | 1:m7 | 1:m7 4 | 1:m7 |",
      "A lead | 1q b3e 4e 5q -q | b7q 5e 4e b3q -q | 1q b3e 4e 5e 6e b7q | 4q 6e 4e 1h | 1q b3e 4e 5q -q | b7q 5e 4e b3q -q | 1'q b7e 5e 4q 6q | 1h -h |",
      "B chords | b3:maj7 | 4 | 1:m7 | 1:m7 | b3:maj7 | 4 | 5:m7 | 1:m7 |",
      "B lead | 2'e b7e 2'q b7e 5e b7q | 1'h 6q 4q | 5e 4e 5q b3e 1e b3q | 1h -h | 2'e b7e 2'q b7e 5e b7q | 1'h 6q 4'q | 4'q 2'e 1'e b7q 2'q | 1'h -h |",
      "C chords | 1:m7 | 1:m7 | 1:m7 | 4 1:m7 |",
      "C lead | 1e -e 1e -e b3q 4q | 5e -e 5e -e b7q 5q | 1'e -e 1'e -e b7q 5q | 4q 6q 1h |",
      "bass A Re -e 8s -s 7e Re -e 5,e 7,e | B Re -s Rs -e 8e Rq 5,e 7,e | C Re -h -e Rq",
      "drums A K x..x......x..... S ....X.......X... H x.xxx.x.x.xxx.x. | B K x..x..x...x..x.. S ....X..x....X..x H xxxxx.xxxxxxx.xx | C K x............... S ................ H ....x.......x..."
    ],
    spin_cycle: [
      "title Odd Socks",
      "key B minor | bpm 94 | 4/4 | swing 58 | phrase 2 | lift +2",
      "form in2 A8 B8 W8 W4 solo2 B12 end2",
      "band epiano ooh vibes strings sub | x.........x..... | kick_808 snare_fat hat",
      "A chords | 1:m7 | b6:maj7 | 1:m7 | 5:m7 1:m7 | 1:m7 | b6:maj7 | 4:m7 | b7 1:m7 |",
      "A lead | 5e b3e 5e b3e 1q -q | 1e 1e b3e 4e b3q 1q | 5e b3e 5e b7e 5q -q | 4e 2e b7,e 2e 1h | 5e b3e 5e b3e 1q -q | 1e 1e b3e 5e b6q 5q | 4e b6e 4e b3e 1q 4q | 2e 4e 2e b7,e 1h |",
      "B chords | 1:m7 | b6:maj7 4:m7 | 1:m7 | b7 1:m7 | 1:m7 | b6:maj7 4:m7 | b6:maj7 | b7 1:m7 |",
      "B lead | 1'q b7e 5e b7q 5q | b3e 5e b3e 1e 4h | 1'q b7e 5e b7e 1'e b3'q | 2'e 1'e b7e 5e 1'h | 1'q b7e 5e b7q 5q | 5e b6e 5e b3e 4h | b3'e 2'e 1'e b7e 1'q 5q | 4e 5e b7e 5e 1'h |",
      "bass A Rq. Re -q 5,e 7,e | B Rq -e Re Re -e 5,q",
      "drums A K x.....x..xx..... S ....X.......X... H x.x.x.x.x.x.x.x. | B K x..x..x...x..x.. S ....X.......X..x H x.xxx.x.x.xxx.xx | W K x.......x....... S ....X.......X... H x.x.x.x.x.x.x.x."
    ],
    xmas_in_july: [
      "title Thirty-One Degrees",
      "key Bb major | bpm 88 | 4/4 | swing 54 | phrase 2 | lift +2",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band steeldrum choir organ organ sub | ..x...x...x...x. | kick rim sleigh",
      "A chords | 1 | 4 | 1 | 5 | 1 | 4 | 5 | 1 |",
      "A lead | -e 5e 5e 3e 5q 3q | -e 6e 6e 4e 6h | -e 5e 5e 3e 1'q 5q | 4e 5e 4e 2e 5h | -e 5e 5e 3e 5q 3q | -e 6e 6e 4e 1'h | 7e 6e 5e 4e 2q 4q | 3q 1h. |",
      "B chords | 1 | 6:m | 4 | 5 | 1 | 6:m | 4 5 | 1 |",
      "B lead | 3'q 2'e 1'e 5q 1'q | 6q 1'e 6e 3h | 4q 6e 1'e 1'q 6q | 7q 1'q 2'h | 3'q 2'e 1'e 5q 1'q | 6q 3'e 2'e 1'q 6q | 4e 6e 1'q 7e 2'e 5q | 1'h. -q |",
      "C chords | 2:m | 3:m | 4 | 5 |",
      "C lead | 4q 2q 6q 4q | 5q 3q 7q 5q | 6q 4q 1'q 6q | 5e 5e 7e 7e 2'q 7q |",
      "bass A -q Re Re 5,q Rq | B Rq -e 5,e Rq 3q | C Rh Rh",
      "drums A K ........x....... S ........X....... H ..x...x...x...x. | B K x.......x....... S ........X......x H x.x.x.x.x.x.x.x. | C K ................ S ........X....... H x...x...x...x..."
    ],
    long_jam: [
      "title Bumper to Bumper",
      "key A major | bpm 148 | 4/4 | swing 50 | phrase 2 | lift +1",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band bone choir brass square upright | ..x...x...x...x. | kick snare_tight hat_open",
      "A chords | 1 | 1 | 2:m | 2:m | 5 | 5:7 | 1 | 5 |",
      "A lead | 3q 3q 1e 3e 5q | 3h -h | 4q 4q 2e 4e 6q | 4h -h | 5q 5q 2e 5e 7q | 5e 6e 4q 2h | 3q 5q 1'q 5q | 7q 6q 5h |",
      "B chords | 1 | 4 | 1 | 5 | 1 | 4 | 5 | 1 |",
      "B lead | 1'q 1'e 5e -e 3e 5q | 6q 6e 4e -e 1e 4q | 5q 5e 3e -e 1e 3q | 2h 5h | 1'q 1'e 5e -e 3e 5q | 6q 6e 1'e -e 6e 4q | 5e 5e 6e 7e -e 5e 2'q | 1'h -h |",
      "C chords | 6:m | 6:m | 4 | 5 |",
      "C lead | 6q -q 6e 5e 3q | 6q -q 1'q -q | 4q -q 4e 5e 6q | 5h 7h |",
      "bass A Rq 3q 5q 3q | B Rq 3q 5q 8q | C Rq -q Rq -q",
      "drums A K x.......x....... S ....X.......X... H ..x...x...x...x. | B K x.......x.x..... S ....X.......X.x. H ..X...X...X...X. | C K x.......x....... S ............X... H ..x...x...x...x."
    ],
    counted_sheep: [
      "title One More Fence",
      "key D mixolydian | bpm 108 | 6/8 | swing 50 | phrase 4 | lift +2",
      "form in4 A16 B16 A16 C8 solo4 B24 end4",
      "band fiddle ooh tinwhistle steel cello | x...x.x...x. | bodhran bodhran_tap tamb",
      "A chords | 1 | 1 | b7 | b7 | 1 | 4 | 5 | 1 |",
      "A lead | 5,e 1e 3e 5q 3e | 5e 3e 1e 3q. | 4e 2e b7,e 2q 4e | 4e 2e b7,e 2q. | 5,e 1e 3e 5q 1'e | 6e 5e 4e 1'q. | 5e 4e 3e 2e 3e 4e | 1q. 1q. |",
      "B chords | 1 | 1 | b7 | b7 | 1 | 4 | 5 | 1 |",
      "B lead | 1'q 1'e 1'e 5e 3e | 5e 6e 5e 5e 3e 1e | 2'q 2'e 2'e b7e 4e | b7e 1'e b7e b7q. | 1'q 1'e 1'e 5e 3e | 4e 5e 6e 6e 5e 4e | 5e 6e 5e 4e 3e 2e | 1q. 1q. |",
      "C chords | 6:m | 2:m | 4 | 5 |",
      "C lead | 3e 1e 6,e 3q 1e | 4e 2e 6,e 4q 2e | 6e 4e 1e 6q 4e | 5q. 5q. |",
      "bass A Rq. 5,q. | B Rq Re 5,q 5,e | C Rh.",
      "drums A K x.....x..... S ............ H x.x.x.x.x.x. | B K x.....x..... S ..x.x...x.x. H x.x.x.x.x.x. | C K x........... S ............ H x.....x....."
    ],
    spring_street: [
      "title Boing",
      "key C minor | bpm 118 | 4/4 | swing 50 | phrase 2 | lift +3",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band strings choir brass clav slap | ..x...x...x...x. | kick_hard clap hat_open",
      "A chords | 1:m7 | 1:m7 | 4:m7 | 4:m7 | b6:maj7 | b7 | 1:m7 | 5 |",
      "A lead | 5h b3q 1e b3e | 5h b7q 5e b3e | 4h 1q b6,e 1e | 4h b6q 4e 1e | b3h 1q b6,e 1e | 2h b7,q 4,e b7,e | 1h b3q 5e b3e | 2h -h |",
      "B chords | b3 | b7 | 4:m7 | 5 | b3 | b7 | b6:maj7 5 | 1:m7 |",
      "B lead | 5q 5e b7e b3'q 2'q | 2'e 1'e b7h. | 1'q 1'e b3'e b6q 1'q | 7h 2'h | 5q 5e b7e b3'q 2'q | 4'e b3'e 2'q b7q 2'q | 1'q b6q 7q 2'q | 1'h -h |",
      "C chords | 1:m7 | 1:m7 | b6:maj7 | 5 |",
      "C lead | 1e 1e b3e 1e 5q b3q | 1e 1e b3e 1e b7q 5q | 1'e 1'e b6e 1'e b3'q 1'q | 7q 2'q 7q 5q |",
      "bass A Re 8e Re 8e Re 8e Re 8e | B Re 8e Re 8e 5,e 5e R,e 7,e | C Rq -q Rq -q",
      "drums A K x...x...x...x... S ....X.......X... H ..x...x...x...x. | B K x...x...x...x... S ....X.......X... H x.X.x.X.x.X.x.Xx | C K x...x...x...x... S ................ H ................"
    ],
    hotel_hibernate: [
      "title Checkout Is in April",
      "key A minor | bpm 126 | 4/4 | swing 50 | phrase 2 | lift +3",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band flute choir trumpet nylon upright | x..x..x...x..x.. | surdo tamborim shaker",
      "A chords | 1:m7 | 4:m7 | b7:7 | b3:maj7 | b6:maj7 | 2:m7b5 | 5:7 | 1:m7 |",
      "A lead | 5q. b3e 5q b3q | 4q. 1e 4h | 4q. 2e 4q 2q | b3q. b7,e b3h | b3q. 1e b3q 1q | 2q. b6,e 2h | 2q 4q 2q 7,q | 1h. -q |",
      "B chords | b3:maj7 | b3:maj7 | b7 | b7 | 4:m7 | 1:m7 | 5:7 | 1:m7 |",
      "B lead | b7q b7e 5e -e b7e 2'q | b7h -h | 2'q 2'e b7e -e 4e b7q | 2'h -h | b3'q 1'e b6e -e 1'e b3'q | 1'q b7e 5e -e b3e 5q | 4e 5e 7e 2'e -e 7e 5q | 1'h -h |",
      "C chords | b6:maj7 | b7 | 1:m7 | 5:7 |",
      "C lead | 1'q b3'q 1'q b6q | 2'q 4'q 2'q b7q | b3'q 1'q 5q b3q | 2q 4q 7q 2'q |",
      "bass A Rq. 5e 5q. Re | B Rq. 5,e 5,q. Re | C Rh 5,h",
      "drums A K x.....x.x.....x. S x..x..x...x..x.. H x.x.x.x.x.x.x.x. | B K x..xx..xx..xx..x S X.xX.xX.X.X.xX.x H xxxxxxxxxxxxxxxx | C K x.......x....... S ................ H x..x..x...x..x.."
    ],
    in_one_ear: [
      "title Bom",
      "key Eb major | bpm 72 | 12/8 | swing 50 | phrase 1 | lift +1",
      "form in1 A4 B4 A4 C2 solo1 B6 end1",
      "band choir ooh vibes musicbox upright | xxxxxxxxxxxx | kick_soft snap brush",
      "A chords | 1 | 6:m | 4 | 5 |",
      "A lead | 1'q. 1'q 7e 5q. 3q. | 3q. 3q 5e 6q. 3q. | 4q. 4q 5e 6q. 1'q. | 7q. 5q 6e 2q. 5q. |",
      "B chords | 1 | 6:m | 4 | 5 1 |",
      "B lead | 3'q. 3'q 2'e 1'q. 5q. | 1'q. 1'q 6e 3h. | 6q. 1'q 6e 4'q. 1'q. | 2'q. 7q 5e 1'h. |",
      "C chords | 2:m | 5 |",
      "C lead | 4q 4e 4q 4e 6q. 4q. | 5q 5e 5q 5e 7h. |",
      "bass A Rq. Rq Re 5,q. 5,q Re | B Rq. Rq 3e 5q. 5q 3e | C Rh. Rh.",
      "drums A K x.....x..... S ...X.....X.. H xxxxxxxxxxxx | B K x....xx..... S ...X.....X.x H xxxxxxxxxxxx | C K x........... S .........X.. H x..x..x..x.."
    ],
    side_b: [
      "title The Scratch",
      "key G minor | bpm 124 | 4/4 | swing 64 | phrase 2 | lift +2",
      "form in2 A8 B8 A4x A4x C4x solo2 B8x B4 end2",
      "band clarinet choir mutet banjo upright | ....x.......x... | kick_hard snare_brush hat_foot",
      "A chords | 1:m | 1:m | 4:m | 5:7 | 1:m | 1:m | 5:7 | 1:m |",
      "A lead | 5e 1'e 5e b3e 5q 1q | b3e 5e b3e 1e 5,h | b6e 1'e b6e 4e b6q 1q | 2e 4e 2e 7,e 5,h | 5e 1'e 5e b3e 5q 1q | b3'q 2'e 1'e 5h | 4e 5e 7e 2'e 4'q 2'q | 1'h -h |",
      "B chords | 1:m | b7 | b6 | 5:7 | 1:m | b7 | 5:7 | 1:m |",
      "B lead | 1'q -e 1'e b3'e 2'e 1'q | b7q -e b7e 2'e 1'e b7q | b6q -e b6e 1'e b7e b6q | 5h -h | 1'q -e 1'e b3'e 2'e 1'q | 4'q 2'e b7e 2'h | 7e 2'e 4'e 2'e 7q 5q | 1'h -h |",
      "C chords | 4:m | 1:m | 5:7 | 1:m |",
      "C lead | 4q b6e 1'e 4'q 1'q | b3'q 1'e 5e b3h | 2q 4e 7e 2'q 4'q | b3'e 2'e 1'e 5e 1'h |",
      "bass A Rq 3q 5q 3q | B Rq 8q 5q 3q | C Rh 5h",
      "drums A K x...x...x...x... S ....X.......X... H x..xx..xx..xx..x | B K x...x...x...x... S ....X..x....X..x H ..X...X...X...X. | C K x.......x....... S ....X.......X... H x...x...x...x..."
    ],
    lair_sunday: [
      "title Even Evil Needs a Lie-in",
      "key E minor | bpm 138 | 4/4 | swing 50 | phrase 2 | lift +3",
      "form in2 A8 K4 B8 A4 K4 solo2 B12 end2",
      "band twang ooh trumpet vibes mute | hold | kick snare_tight bongo_hi",
      "A chords | 1:m | 1:m | 1:m | 1:m | 4:m | 1:m | 5:7 | 1:m |",
      "A lead | 1q b3e 2e 1q 5,q | b6,q 5,h. | 1q b3e 2e 1q 5q | b5e 4e b3h. | 4q b6e 5e 4q 1q | b3q 1h. | 2e 4e 7e 2'e 7q 5q | 1h -h |",
      "B chords | 1:m | 4:m | 1:m | 5:7 | 1:m | 4:m | b6 5:7 | 1:m |",
      "B lead | 1'e 1'e 1'e 5e b3'q 1'q | 4'e 4'e 4'e 1'e b6q 1'q | b3'e b3'e b3'e 1'e 5q 1'q | 2'q 7q 5h | 1'e 1'e 1'e 5e b3'q 1'q | 4'e 4'e 4'e 1'e b6q 4'q | b3'q 1'q 2'q 7q | 1'h -h |",
      "bass A Re Re Re Re Re Re 5,e 7,e | B Re Re 8e Re Re Re 5e 7e",
      "drums A K x.....x.x....... S ....X.......X... H x.xxx.xxx.xxx.xx | B K x...x...x...x... S ....X.X.....X.X. H x.x.x.x.x.x.x.x. | K K ................ S ................ H x...x...x...x..."
    ],
    hamster_power: [
      "title Full Hamster",
      "key F minor | bpm 140 | 4/4 | swing 50 | phrase 2 | lift +2",
      "form in2 A8 B8 A8 C4 solo2 B12 end2",
      "band pluck choir supersaw strings reese | hold | kick_hard snare_fat hat",
      "A chords | 1:m | 1:m | b6 | b7 | 1:m | 1:m | b6 | b7 |",
      "A lead | 1e 5e 1'e 5e b3'q 1'q | b7q 5q b3h | 1e b3e b6e b3e 1'q b6q | b7q 4q 2h | 1e 5e 1'e 5e b3'q 1'q | b7q 5q b3q 5q | 1'e b6e 1'e b3'e 1'q b6q | 2'q b7q 2'h |",
      "B chords | b6 | b7 | 1:m | 1:m | b6 | b7 | b3 | 5:m 1:m |",
      "B lead | b3'h 1'q b3'q | 4'q 2'h. | b3'h 1'q 5q | b3'q 2'q 1'h | b3'h 1'q b3'q | 4'q 2'q 4'q 5'q | 5'h b3'q b7q | 2'q b7q 1'h |",
      "C chords | 1:m | 1:m | 4:m | 5 |",
      "C lead | 1e 1e -e 1e b3e 1e 5q | 1e 1e -e 1e b3e 1e 5q | 4e 4e -e 4e b6e 4e 1'q | 5e 5e 7e 7e 2'e 2'e 7q |",
      "bass A Rh -q R,q | B Rq. Re -q 5,q | C Re Re -q Re Re -q",
      "drums A K x.........x..... S ....X.......X... H x.x.x.x.x.x.x.x. | B K x.........x..x.. S ....X..x.x..X..x H x.xxx.xxx.xxx.xx | C K x...x...x.x.xxxx S ............X.X. H x...x...x...x..."
    ],
    ninth_course: [
      "title Quick, Quick, Slow",
      "key D hijaz | bpm 165 | 7/8 | swing 50 | phrase 4 | lift +2",
      "form in4 A16 B16 A16 C8 solo4 B24 end4",
      "band trumpet choir clarinet accordion tuba | ..x...x...x... | dum tek tamb",
      "A chords | 1 | 1 | b2 | 1 | 4:m | 1 | b2 | 1 |",
      "A lead | 1q 3q 5q. | 5e 4e 3e b2e 1q. | b2q 4q b6q. | 5e 4e 3e b2e 1q. | 4q b6q 1'q. | b7e b6e 5e 4e 5q. | b6e 5e 4q b2q. | 1q 3q 1q. |",
      "B chords | 1 | b7:m | b7:m | 1 | 4:m | b7:m | b2 | 1 |",
      "B lead | 1'e 1'e 1'q 5q. | b2'e 1'e b7q b2'q. | b2'e 1'e b7q 4q. | 5q 3q 5q. | 1'e 1'e 4'q 1'q. | b2'e 1'e b7q b2'q. | b6e 5e 4q b2q. | 1q 5q 1q. |",
      "C chords | 1 | 1 | 1 | 1 |",
      "C lead | 1q 1q 1q. | 3q 3q 3q. | 5q 5q 5q. | 1'q 1'q 1'q. |",
      "bass A Rq 5,q Rq. | B Rq 5,q Re 5,e 5,e | C Rq Rq Rq.",
      "drums A K x.......x..... S ....x.......x. H x.x.x.x.x.x.x. | B K x...x...x..... S ....x...X...xx H x.x.x.x.x.x.x. | C K x...x...x..... S x...x...X..... H .............."
    ],
    whisper_valley: [
      "title A Hundred Years of Shh",
      "key C# minor | bpm 152 | 4/4 | swing 50 | phrase 2 | lift +3",
      "form in2 A8z B8z A4z A4z C4z solo2 B8z B4 end2",
      "band saw choir shawm mute reese | x.x.x.x.x.x.x.x. | kick_hard snare_fat cowbell",
      "A chords | 1:5 | 1:5 | b2:5 | 1:5 | 1:5 | 1:5 | b6 b7 | 1:5 |",
      "A lead | 1e 1e 5e 1e b6q 5q | 1e 1e 5e 1e 4q b3q | b2e b2e b6e b2e 5q 4q | b3q 2q 1h | 1e 1e 5e 1e b6q 5q | 1e 1e 5e 1e b7q 5q | b6q 1'q b7q 2'q | 1'h -h |",
      "B chords | 1:m | b6 | b3 | b7 | 1:m | b6 | b7 | 1:m |",
      "B lead | 5q 1'q b3'h | b3'q 2'e 1'e 1'h | b7q b3'q 5'h | 4'q b3'e 2'e 2'h | 5'q b3'q 1'h | 1'q b3'e 1'e b6h | b7q 2'q 4'q 2'q | 1'h. -q |",
      "C chords | 1:5 | 1:5 | b2:5 | 5 |",
      "C lead | 1q -q 1e 1e b3q | 1q -q 1e 1e 4q | b2q -q b2e b2e 4q | 5q 7q 2'q 7q |",
      "bass A Re Re Rq Re Re Rq | B Re Re Re Re Re Re Re Re | C Rq -q Re Re -q",
      "drums A K x.x.....x.x..... S ........X....... H x...x...x...x... | B K xxxxxxxxxxxxxxxx S ....X.......X... H x.x.x.x.x.x.x.x. | C K x.......x.x..... S ............X... H x..............."
    ]
  };
})(typeof window !== 'undefined' ? window : globalThis);
