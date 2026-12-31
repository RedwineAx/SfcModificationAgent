```mermaid
flowchart TD
n0(["Init"])
n3["WaitFirstStart"]
n6["InitSettings"]
n9["JmpWaitForStart"]
n12["WaitWpcInPos"]
n15["GetProcessCounter"]
n18["IncrementRework"]
n21["WriteProcessCounter"]
n24["SetProcessState"]
n30["MsgTooManyAttempts"]
n36["CheckGripper"]
n42["M140ZInit_7"]
n46["M220_M930ZWork"]
n49["Wait__10"]
n50["Act_MOVE_MIDDLE"]
n53["dummy_Vert"]
n57["JI_Msg_Calib"]
n61["ChkRotation180"]
n67["Servo01_MovNeg"]
n70["M140ZWork_6"]
n73["Wait_6"]
n76["M931ZWork_6"]
n79["Wait_6_1"]
n82["Act_MOVE_UP"]
n85["M931ZInit_6"]
n88["Servo01_MovePos"]
n91["M931ZWork_6_1"]
n94["Wait_6_2"]
n97["Act_MOVE_DOWN_2"]
n100["Wait_6_3"]
n103["M931ZInit_6_1"]
n106["Wait_6_4"]
n109["M140ZInit_6"]
n112["Wait_6_5"]
n115["Servo01_Home6"]
n121["SetResultREW"]
n127["CamStart"]
n128["CheckServo"]
n132["CheckCamResult"]
n136["CalcValues"]
n139["CheckAngle"]
n145["Servo01_Pre1"]
n150["Servo01_Pre2"]
n156["M140ZWork"]
n159["Wait_3"]
n162["M931ZWork"]
n165["Wait_3_1"]
n168["Act_MOVE_UP_2"]
n171["M631ZInit_1"]
n174["Servo01_EndP"]
n177["M931ZWork_1"]
n180["Wait_5"]
n183["Act_MOVE_DOWN_3"]
n186["Wait_5_2"]
n189["M931ZInit"]
n192["Wait_5_3"]
n195["M140ZInit"]
n198["Wait_7"]
n201["A390_CamStart_2"]
n204["CalcValues_2"]
n207["DecisionAfter"]
n213["Servo01_Home2"]
n216["CallWriteAlignData_B"]
n219["DlgBadAngle2"]
n227["M220_M930ZInit22"]
n230["NoAutoStop_NOK"]
n235["SetPartState"]
n238["CallWriteAlignData"]
n243["MsgBadAngle"]
n247["CallWriteAlignData_C"]
n250["M931ZInit_8"]
n253["M220_M930ZInit__8"]
n256["M140ZInit_8"]
n259["Act_MOVE_DOWN_1"]
n262["NoAutoStop_REW"]
n271["DummyStartProcAngle"]
n274["JumpIn_dummy"]
n278["CallSubSfcMoveLifterDownAndServoToZero"]
n281["DummySubSfc"]
n282["WriteCheckRD_01"]
n285["CheckRD_02"]
n288["WriteCheckRD_03"]
n291["WriteAngleValue"]
n294["CheckResult"]
n298["ResultOK"]
n303["ResultOK_RotOn"]
n312["DlgAngleNok"]
n319["SetResultNokorRew"]
n322["WriteErrorOnMDT_0"]
n325["DummyWriteMDT__"]
n328["WriteDate_NOK"]
n332["WriteError_2"]
n336["GenerateResult"]
n342["JMP_Result_Rework"]
n345["Set_Result_Rework"]
n350["JMP_Result_Skipped"]
n353["Set_Result_Skipped"]
n358["JMP_Result_Abort"]
n361["Set_Result_Abort"]
n366["JMP_Result_NOK"]
n369["Set_Result_NOK"]
n374["Msg_ResultMissing"]
n378["JI_SequenceEnd"]
n25{"AltD25"}
n34{"AltC34"}
n35{"ParaD35"}
n37{"AltD37"}
n45{"AltC45"}
n54{"ParaC54"}
n58{"AltD58"}
n62{"AltD62"}
n118{"AltC118"}
n125{"AltC125"}
n126{"ParaD126"}
n129{"ParaC129"}
n133{"AltD133"}
n140{"AltD140"}
n155{"AltC155"}
n208{"AltD208"}
n220{"AltD220"}
n226{"AltC226"}
n234{"AltC234"}
n244{"AltD244"}
n269{"AltC269"}
n270{"AltC270"}
n277{"ParaD277"}
n295{"AltD295"}
n306{"AltD306"}
n309{"AltD309"}
n317{"AltC317"}
n318{"AltC318"}
n331{"AltC331"}
n333{"ParaC333"}
n337{"AltD337"}
n377{"AltC377"}

n0 -->|OK| n3
n3 -->|RUNNING| n6
n6 -->|TRUE| n9
n9 -->|RUNNING| n12
n12 -->|OK| n15
n15 -->|OK| n18
n18 -->|TRUE| n21
n21 -->|OK| n24
n25 -->|OK| n34
n25 -->|NOK| n30
n30 -.->|OK| n366
n37 -->|JUMP1| n45
n37 -->|TRUE| n42
n42 -->|OK_NSTEP| n45
n46 -->|OK_NSTEP| n49
n50 -->|OK| n53
n54 -->|TRUE| n57
n58 -->|OK| n61
n62 -->|JUMP1| n118
n62 -->|TRUE| n67
n67 -->|OK| n70
n70 -->|OK_NSTEP| n73
n73 -->|TRUE| n76
n76 -->|OK_NSTEP| n79
n79 -->|TRUE| n82
n82 -->|OK| n85
n85 -->|OK_NSTEP| n88
n88 -->|OK| n91
n91 -->|OK_NSTEP| n94
n94 -->|TRUE| n97
n97 -->|OK| n100
n100 -->|TRUE| n103
n103 -->|OK_NSTEP| n106
n106 -->|TRUE| n109
n109 -->|OK_NSTEP| n112
n112 -->|TRUE| n115
n115 -->|OK| n118
n58 -->|AUTO_STOP| n121
n121 -.->|TRUE| n378
n129 -->|OK| n132
n133 -->|RESULT_OK| n136
n136 -->|TRUE| n139
n140 -->|JUMP1| n155
n140 -->|JUMP2| n145
n145 -->|OK| n155
n140 -->|JUMP3| n150
n150 -->|OK| n155
n140 -->|JUMP4| n155
n156 -->|OK_NSTEP| n159
n159 -->|TRUE| n162
n162 -->|OK_NSTEP| n165
n165 -->|TRUE| n168
n168 -->|OK| n171
n171 -->|OK_NSTEP| n174
n174 -->|OK| n177
n177 -->|OK_NSTEP| n180
n180 -->|TRUE| n183
n183 -->|OK| n186
n186 -->|TRUE| n189
n189 -->|OK_NSTEP| n192
n192 -->|TRUE| n195
n195 -->|OK_NSTEP| n198
n198 -->|TRUE| n201
n201 -->|OK| n204
n204 -->|TRUE| n207
n208 -->|RESULT_OK| n234
n208 -->|RESULT_NOK| n213
n213 -->|OK| n216
n216 -->|OK| n219
n220 -->|NOK| n226
n220 -.->|OK| n57
n227 -->|OK_NSTEP| n230
n230 -.->|AUTO_STOP| n274
n235 -->|TRUE| n238
n238 -->|OK| n270
n133 -->|TRUE| n243
n244 -->|OK| n247
n247 -->|OK| n250
n250 -->|OK_NSTEP| n253
n253 -->|OK_NSTEP| n256
n256 -->|OK_NSTEP| n259
n259 -->|OK| n262
n262 -.->|TRUE| n274
n244 -.->|NOK| n57
n271 -->|TRUE| n274
n274 -->|TRUE| n277
n278 -->|RUNNING| n281
n282 -->|OK| n285
n285 -->|TRUE| n288
n288 -->|OK| n291
n291 -->|OK| n294
n295 -->|RESULT_OK| n298
n298 -->|TRUE| n331
n295 -->|JUMP1| n303
n303 -->|TRUE| n331
n306 -->|JUMP2| n318
n309 -->|JUMP3| n312
n312 -->|OK| n317
n309 -->|TRUE| n317
n319 -->|TRUE| n322
n322 -->|TRUE| n325
n325 -->|TRUE| n328
n328 -->|OK| n331
n333 -->|TRUE| n336
n337 -->|RESULT_OK| n377
n337 -->|RESULT_REW| n342
n342 -->|TRUE| n345
n345 -->|TRUE| n377
n337 -->|PROC_SKIPPED| n350
n350 -->|TRUE| n353
n353 -->|TRUE| n377
n337 -->|PROC_ABORT| n358
n358 -->|TRUE| n361
n361 -->|TRUE| n377
n337 -->|RESULT_NOK| n366
n366 -->|TRUE| n369
n369 -->|TRUE| n377
n337 -->|TRUE| n374
n374 -->|FALSE| n377
n378 -.->|WAIT| n9
n34 --> n35
n35 ==> n36
n35 ==> n50
n45 --> n46
n118 --> n125
n125 --> n126
n126 ==> n127
n126 ==> n128
n155 --> n156
n226 --> n227
n234 --> n235
n269 --> n270
n270 --> n271
n277 ==> n278
n277 ==> n282
n295 --> n306
n306 --> n309
n317 --> n318
n318 --> n319
n331 --> n332
n377 --> n378
n24 --> n25
n36 --> n37
n49 ==> n54
n53 ==> n54
n57 --> n58
n61 --> n62
n127 ==> n129
n128 ==> n129
n132 --> n133
n139 --> n140
n207 --> n208
n219 --> n220
n243 --> n244
n281 ==> n333
n294 --> n295
n332 ==> n333
n336 --> n337
```
