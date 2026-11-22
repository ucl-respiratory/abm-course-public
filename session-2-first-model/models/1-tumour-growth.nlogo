
; ============================================================
; SESSION 2 - MODEL 1: "Tumour growth from simple rules"
; Computational Cancer MSc - Agent-Based Modelling
;
; Every cell (a "turtle" in NetLogo) follows THREE simple rules
; each tick:
;   1. maybe DIVIDE   (make a copy in a neighbouring space)
;   2. maybe DIE      (disappear)
;   3. do nothing otherwise
;
; No one tells the tumour how big to get - its size EMERGES
; from these local rules. That is the whole idea of ABM.
;
; READING THIS FILE AS TEXT:
;   The model code is everything from here down to the line
;   that says "END OF MODEL CODE". That is the only part you
;   need to read or edit. Everything after it is generated
;   automatically by NetLogo - see the note there.
; ============================================================

turtles-own [
  age            ; how many ticks this cell has been alive
]

; ------------------------------------------------------------
; SETUP: clear the world and place the starting cell(s)
; ------------------------------------------------------------
to setup
  clear-all
  ; create the initial cells at the centre of the world
  create-turtles initial-cells [
    setxy 0 0                 ; start in the middle
    set color red
    set shape "circle"
    set size 1
    set age 0
  ]
  reset-ticks
end

; ------------------------------------------------------------
; GO: run one time-step. Every living cell acts once.
; ------------------------------------------------------------
to go
  ; if every cell has died, stop the simulation
  if not any? turtles [ stop ]

  ask turtles [
    set age age + 1
    cell-step               ; each cell follows the rules
  ]
  tick                      ; advance the clock + update plots
end

; ------------------------------------------------------------
; CELL-STEP: the rules for ONE cell.
; This is the heart of the model - the part students edit.
; ------------------------------------------------------------
to cell-step               ; turtle procedure
  ; RULE 1 - DEATH: with some probability, the cell dies.
  if random-float 1.0 < death-probability [
    die                    ; remove this cell, then stop
  ]

  ; RULE 2 - DIVISION: with some probability, the cell divides,
  ; but ONLY if there is an empty neighbouring patch to grow into
  ; (cells cannot pile up infinitely - this is "contact inhibition").
  if random-float 1.0 < division-probability [
    let free-spot one-of neighbors with [ not any? turtles-here ]
    if free-spot != nobody [
      hatch 1 [             ; make one daughter cell...
        move-to free-spot   ; ...and place it in the empty spot
        set age 0
      ]
    ]
  ]
end

; ============================================================
; END OF MODEL CODE - you can stop reading here.
;
; Everything below this line is written automatically by
; NetLogo when you save. Do NOT edit it by hand - change these
; things in the NetLogo app instead. The sections, separated
; by "@#$#@#$#@" lines, are:
;
;   1. Interface   - position and settings of the world view,
;                    buttons, sliders, monitor and plot
;                    (edit on the Interface tab)
;   2. Info        - the documentation text (Info tab)
;   3. Shapes      - drawings for turtle shapes (circle, bug,
;                    cow...) - NetLogo's default shape library
;   4. Version     - which NetLogo version saved the file
;   5. Other       - link shapes and settings, mostly empty
;
; NetLogo requires these sections in this exact order and does
; not allow comments inside them, so this note sits here.
; ============================================================
@#$#@#$#@
GRAPHICS-WINDOW
320
10
685
375
-1
-1
7.0
1
10
1
1
1
0
0
0
1
-25
25
-25
25
1
1
1
ticks
30.0

BUTTON
10
15
80
48
setup
setup
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
90
15
160
48
go
go
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
0

BUTTON
170
15
250
48
go once
go
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
0

SLIDER
10
60
180
93
division-probability
division-probability
0
1
0.3
0.01
1
NIL
HORIZONTAL

SLIDER
10
100
180
133
death-probability
death-probability
0
1
0.02
0.01
1
NIL
HORIZONTAL

SLIDER
10
140
180
173
initial-cells
initial-cells
1
50
1
1
1
NIL
HORIZONTAL

MONITOR
200
60
320
105
living cells
count turtles
0
1
11

PLOT
10
190
310
340
Tumour size over time
time (ticks)
cells
0.0
200
0.0
500
true
false
"" ""
PENS
"cells" 1.0 0 -16777216 true "" "plot count turtles"
@#$#@#$#@
## WHAT IS IT?

This is a deliberately simple agent-based model of tumour growth, built for
Session 2 of the Agent-Based Modelling course (Computational Cancer MSc).

Each red circle is a single tumour cell. Every cell follows the same three
local rules on each time-step: it may **divide** into an empty neighbouring
space, it may **die**, or it may do nothing. Nobody programs the overall shape
or size of the tumour - that pattern **emerges** from many cells each following
these simple rules. This is the central idea of agent-based modelling.

## HOW IT WORKS

On each tick, every living cell:

1. **Dies** with probability `death-probability`, OR
2. **Divides** with probability `division-probability`, but only if there is an
   empty neighbouring patch to divide into (a simple form of *contact
   inhibition* - cells cannot occupy the same space).

Because division needs empty space, growth naturally slows as the tumour gets
crowded - even though no rule mentions a maximum size.

## HOW TO USE IT

1. Press **setup** to place the starting cell(s) in the centre.
2. Press **go** to run the simulation (press again to stop).
3. Move the sliders and watch what changes:
   - `division-probability` - how likely each cell is to divide.
   - `death-probability` - how likely each cell is to die.
   - `initial-cells` - how many cells you start with.

The plot and the monitor show the number of living cells over time.

## THINGS TO NOTICE

- Watch the tumour edge. Where do most **divisions** happen - in the crowded
  centre, or at the free-space edge? Why?
- With low death and moderate division, growth slows down on its own. What
  causes that, given there is no rule setting a maximum size?

## THINGS TO TRY

- Set `death-probability` slightly **above** `division-probability`. What
  happens to the tumour? Is there a threshold where it stops growing?
- Set `division-probability` very high. Does the tumour grow faster everywhere,
  or only at the edge?
- Start with `initial-cells = 1` vs `initial-cells = 20`. Does the final size
  depend on how many cells you started with?

## EXTENDING THE MODEL (for discussion)

- How would you add a **drug** that increases death probability?
- How would you let some cells become **resistant** to that drug?

- This tumour grows into **empty space**. Real cancers start inside a tissue
  that is already full. What would change if every space were occupied at the
  start? That is Model 2 (`2-clonal-competition.nlogo`).

## CREDITS AND LICENSE

Authored for the UCL Computational Cancer MSc, Agent-Based Modelling course.
Free to use and adapt for teaching. Built for NetLogo / NetLogo Web.
@#$#@#$#@
default
true
0
Polygon -7500403 true true 150 5 40 250 150 205 260 250

airplane
true
0
Polygon -7500403 true true 150 0 135 15 120 60 120 105 15 165 15 195 120 180 135 240 105 270 120 285 150 270 180 285 210 270 165 240 180 180 285 195 285 165 180 105 180 60 165 15

arrow
true
0
Polygon -7500403 true true 150 0 0 150 105 150 105 293 195 293 195 150 300 150

box
false
0
Polygon -7500403 true true 150 285 285 225 285 75 150 135
Polygon -7500403 true true 150 135 15 75 150 15 285 75
Polygon -7500403 true true 15 75 15 225 150 285 150 135
Line -16777216 false 150 285 150 135
Line -16777216 false 150 135 15 75
Line -16777216 false 150 135 285 75

bug
true
0
Circle -7500403 true true 96 182 108
Circle -7500403 true true 110 127 80
Circle -7500403 true true 110 75 80
Line -7500403 true 150 100 80 30
Line -7500403 true 150 100 220 30

butterfly
true
0
Polygon -7500403 true true 150 165 209 199 225 225 225 255 195 270 165 255 150 240
Polygon -7500403 true true 150 165 89 198 75 225 75 255 105 270 135 255 150 240
Polygon -7500403 true true 139 148 100 105 55 90 25 90 10 105 10 135 25 180 40 195 85 194 139 163
Polygon -7500403 true true 162 150 200 105 245 90 275 90 290 105 290 135 275 180 260 195 215 195 162 165
Polygon -16777216 true false 150 255 135 225 120 150 135 120 150 105 165 120 180 150 165 225
Circle -16777216 true false 135 90 30
Line -16777216 false 150 105 195 60
Line -16777216 false 150 105 105 60

car
false
0
Polygon -7500403 true true 300 180 279 164 261 144 240 135 226 132 213 106 203 84 185 63 159 50 135 50 75 60 0 150 0 165 0 225 300 225 300 180
Circle -16777216 true false 180 180 90
Circle -16777216 true false 30 180 90
Polygon -16777216 true false 162 80 132 78 134 135 209 135 194 105 189 96 180 89
Circle -7500403 true true 47 195 58
Circle -7500403 true true 195 195 58

circle
false
0
Circle -7500403 true true 0 0 300

circle 2
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240

circle 3
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 105 105 90

cow
false
0
Polygon -7500403 true true 200 193 197 249 179 249 177 196 166 187 140 189 93 191 78 179 72 211 49 209 48 181 37 149 25 120 25 89 45 72 103 84 179 75 198 76 252 64 272 81 293 103 285 121 255 121 242 118 224 167
Polygon -7500403 true true 73 210 86 251 62 249 48 208
Polygon -7500403 true true 25 114 16 195 9 204 23 213 25 200 39 123

cylinder
false
0
Circle -7500403 true true 0 0 300

dot
false
0
Circle -7500403 true true 90 90 120

face happy
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 255 90 239 62 213 47 191 67 179 90 203 109 218 150 225 192 218 210 203 227 181 251 194 236 217 212 240

face neutral
false
0
Circle -7500403 true true 8 7 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Rectangle -16777216 true false 60 195 240 225

face sad
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 168 90 184 62 210 47 232 67 244 90 220 109 205 150 198 192 205 210 220 227 242 251 229 236 206 212 183

fish
false
0
Polygon -1 true false 44 131 21 87 15 86 0 120 15 150 0 180 13 214 20 212 45 166
Polygon -1 true false 135 195 119 235 95 218 76 210 46 204 60 165
Polygon -1 true false 75 45 83 77 71 103 86 114 166 78 135 60
Polygon -7500403 true true 30 136 151 77 226 81 280 119 292 146 292 160 287 170 270 195 195 210 151 212 30 166
Circle -16777216 true false 215 106 30

flag
false
0
Rectangle -7500403 true true 60 15 75 300
Polygon -7500403 true true 90 150 270 90 90 30
Line -7500403 true 75 135 90 135
Line -7500403 true 75 45 90 45

flower
false
0
Polygon -10899396 true false 135 120 165 165 180 210 180 240 150 300 165 300 195 240 195 195 165 135
Circle -7500403 true true 85 132 38
Circle -7500403 true true 130 147 38
Circle -7500403 true true 192 85 38
Circle -7500403 true true 85 40 38
Circle -7500403 true true 177 40 38
Circle -7500403 true true 177 132 38
Circle -7500403 true true 70 85 38
Circle -7500403 true true 130 25 38
Circle -7500403 true true 96 51 108
Circle -16777216 true false 113 68 74
Polygon -10899396 true false 189 233 219 188 249 173 279 188 234 218
Polygon -10899396 true false 180 255 150 210 105 210 75 240 135 240

house
false
0
Rectangle -7500403 true true 45 120 255 285
Rectangle -16777216 true false 120 210 180 285
Polygon -7500403 true true 15 120 150 15 285 120
Line -16777216 false 30 120 270 120

leaf
false
0
Polygon -7500403 true true 150 210 135 195 120 210 60 210 30 195 60 180 60 165 15 135 30 120 15 105 40 104 45 90 60 90 90 105 105 120 120 120 105 60 120 60 135 30 150 15 165 30 180 60 195 60 180 120 195 120 210 105 240 90 255 90 263 104 285 105 270 120 285 135 240 165 240 180 270 195 240 210 180 210 165 195
Polygon -7500403 true true 135 195 135 240 120 255 105 255 105 285 135 285 165 240 165 195

line
true
0
Line -7500403 true 150 0 150 300

line half
true
0
Line -7500403 true 150 0 150 150

pentagon
false
0
Polygon -7500403 true true 150 15 15 120 60 285 240 285 285 120

person
false
0
Circle -7500403 true true 110 5 80
Polygon -7500403 true true 105 90 120 195 90 285 105 300 135 300 150 225 165 300 195 300 210 285 180 195 195 90
Rectangle -7500403 true true 127 79 172 94
Polygon -7500403 true true 195 90 240 150 225 180 165 105
Polygon -7500403 true true 105 90 60 150 75 180 135 105

plant
false
0
Rectangle -7500403 true true 135 90 165 300
Polygon -7500403 true true 135 255 90 210 45 195 75 255 135 285
Polygon -7500403 true true 165 255 210 210 255 195 225 255 165 285
Polygon -7500403 true true 135 180 90 135 45 120 75 180 135 210
Polygon -7500403 true true 165 180 165 210 225 180 255 120 210 135
Polygon -7500403 true true 135 105 90 60 45 45 75 105 135 135
Polygon -7500403 true true 165 105 165 135 225 105 255 45 210 60
Polygon -7500403 true true 135 90 120 45 150 15 180 45 165 90

square
false
0
Rectangle -7500403 true true 30 30 270 270

square 2
false
0
Rectangle -7500403 true true 30 30 270 270
Rectangle -16777216 true false 60 60 240 240

star
false
0
Polygon -7500403 true true 151 1 185 108 298 108 207 175 242 282 151 216 59 282 94 175 3 108 116 108

target
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240
Circle -7500403 true true 60 60 180
Circle -16777216 true false 90 90 120
Circle -7500403 true true 120 120 60

tree
false
0
Circle -7500403 true true 118 3 94
Rectangle -6459832 true false 120 195 180 300
Circle -7500403 true true 65 21 108
Circle -7500403 true true 116 41 127
Circle -7500403 true true 45 90 120
Circle -7500403 true true 104 74 152

triangle
false
0
Polygon -7500403 true true 150 30 15 255 285 255

triangle 2
false
0
Polygon -7500403 true true 150 30 15 255 285 255
Polygon -16777216 true false 151 99 225 223 75 224

truck
false
0
Rectangle -7500403 true true 4 45 195 187
Polygon -7500403 true true 296 193 296 150 259 134 244 104 208 104 207 194
Rectangle -1 true false 195 60 195 105
Polygon -16777216 true false 238 112 252 141 219 141 218 112
Circle -16777216 true false 234 174 42
Rectangle -7500403 true true 181 185 214 194
Circle -16777216 true false 144 174 42
Circle -16777216 true false 24 174 42
Circle -7500403 false true 24 174 42
Circle -7500403 false true 144 174 42
Circle -7500403 false true 234 174 42

turtle
true
0
Polygon -10899396 true false 215 204 240 233 246 254 228 266 215 252 193 210
Polygon -10899396 true false 195 90 225 75 245 75 260 89 269 108 261 124 240 105 225 105 210 105
Polygon -10899396 true false 105 90 75 75 55 75 40 89 31 108 39 124 60 105 75 105 90 105
Polygon -10899396 true false 132 85 134 64 107 51 108 17 150 2 192 18 192 52 169 65 172 87
Polygon -10899396 true false 85 204 60 233 54 254 72 266 85 252 107 210
Polygon -7500403 true true 119 75 179 75 209 101 224 135 220 225 175 261 128 261 81 224 74 135 88 99

wheel
false
0
Circle -7500403 true true 3 3 294
Circle -16777216 true false 30 30 240
Line -7500403 true 150 285 150 15
Line -7500403 true 15 150 285 150
Circle -7500403 true true 120 120 60
Line -7500403 true 216 40 79 269
Line -7500403 true 40 84 269 221
Line -7500403 true 40 216 269 79
Line -7500403 true 84 40 221 269

x
false
0
Polygon -7500403 true true 270 75 225 30 30 225 75 270
Polygon -7500403 true true 30 75 75 30 270 225 225 270
@#$#@#$#@
NetLogo 6.3.0
@#$#@#$#@
@#$#@#$#@
@#$#@#$#@
@#$#@#$#@
@#$#@#$#@
default
0.0
-0.2 0 0.0 1.0
0.0 1 1.0 0.0
0.2 0 0.0 1.0
link direction
true
0
Line -7500403 true 150 150 90 180
Line -7500403 true 150 150 210 180
@#$#@#$#@
0
@#$#@#$#@
