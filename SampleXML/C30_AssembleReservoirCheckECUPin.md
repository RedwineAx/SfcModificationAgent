```mermaid
flowchart TD
n0(["Init"])
n3["WaitFirstStart"]
n6["InitSettings"]
n9["JmpWaitForStart"]
n12["ExecuteAction"]
n16["ActionBeforeID"]
n19["StartFeeding"]
n22["Reset_RsvFixationCoils"]
n25["Set_Result"]
n30["JmpActionWaitPart"]
n34["Move_FixingCylinderToFixPos"]
n37["CheckPlateFixation"]
n43["DelayTime1"]
n46["Move_PlateFixationToNotFix"]
n50["Call_ToolCheckSfc"]
n53["CheckRsvPosition"]
n59["Msg_RsvNotFixed"]
n65["SetAutoStop_02"]
n71["JmpRead_SetupPlateNumber"]
n74["Read_SetupPlateNumber"]
n77["Check_SetupPlateNumber"]
n83["Msg_IncorrectSetupPlate"]
n90["SetAutoStop_03"]
n96["JmpCheck_RsvInScanPos"]
n100["KeyenceSRReadDataRSV"]
n106["Move_RsvFixationToNotRelease"]
n113["Msg_RsvNotInScanPos"]
n120["SetAutoStop_04"]
n126["DecodingDmcResult"]
n129["ResultOK_ActWaitForPart"]
n134["SetAutoStop_01"]
n141["DefineDataSource"]
n144["Check_ComponentRsvOk"]
n150["Msg_ComponentRsvNok"]
n153["Jmp_SetAutoStop"]
n156["SetAutoStop_05"]
n161["WriteIdentifier"]
n164["MsgCheckWpcData"]
n172["GetPartDataPart"]
n176["LC_PartDelete"]
n182["GetLineControlTimeStamp"]
n185["Write_SetupDateRsvToLC"]
n188["AddPartItemList"]
n191["Set_ProcessStateOk"]
n194["CreatePart"]
n197["ClearPart"]
n200["ResultOK_ActPartIdent"]
n205["ActionDuringValid"]
n208["CheckValidationDone"]
n211["ActionAfterValidation"]
n214["ResultOK_ActDuringValid"]
n219["MsgWrongAction"]
n223["ActionEnd"]
n226["CheckResult"]
n232["JMP_RESULT_SKIP"]
n237["MsgErrorWrongResult"]
n241["SequenceEnd"]
n13{"AltD13"}
n31{"AltD31"}
n38{"AltD38"}
n49{"AltC49"}
n54{"AltD54"}
n60{"AltD60"}
n69{"AltC69"}
n70{"AltC70"}
n78{"AltD78"}
n84{"AltD84"}
n94{"AltC94"}
n95{"AltC95"}
n97{"AltD97"}
n101{"AltD101"}
n110{"AltC110"}
n114{"AltD114"}
n124{"AltC124"}
n125{"AltC125"}
n138{"AltC138"}
n145{"AltD145"}
n160{"AltC160"}
n165{"AltD165"}
n171{"AltC171"}
n173{"AltD173"}
n181{"AltC181"}
n222{"AltC222"}
n227{"AltD227"}
n240{"AltC240"}

n0 -->|OK| n3
n3 -->|RUNNING| n6
n6 -->|TRUE| n9
n9 -->|RUNNING| n12
n13 -->|_actionNumber=ACT_BEFORE_RCV_PART| n16
n16 -->|TRUE| n19
n19 -->|OK| n22
n22 -->|TRUE| n25
n25 -->|RESULT_OK| n222
n13 -->|_actionNumber=ACT_WAIT_FOR_PART| n30
n31 -->|OK| n34
n34 -->|OK_NSTEP| n37
n38 -->|OK| n49
n38 -->|JUMP1| n43
n43 -->|TRUE| n46
n46 -->|OK_NSTEP| n49
n50 -->|OK| n53
n54 -->|OK| n70
n54 -->|NOK| n59
n60 -->|OK| n69
n60 -->|AUTO_STOP| n65
n65 -.->|PROC_SKIPPED| n232
n71 -->|TRUE| n74
n74 -->|OK| n77
n78 -->|OK| n95
n78 -->|NOK| n83
n84 -.->|OK| n71
n84 -->|AUTO_STOP| n90
n90 -.->|AUTO_STOP| n232
n97 -->|OK| n100
n101 -->|OK| n110
n101 -->|NOK| n106
n106 -.->|OK_NSTEP| n232
n97 -->|NOK| n113
n114 -.->|OK| n96
n114 -->|AUTO_STOP| n120
n120 -.->|PROC_SKIPPED| n232
n126 -->|OK| n129
n129 -->|RESULT_OK| n138
n31 -->|AUTO_STOP| n134
n134 -.->|PROC_SKIPPED| n232
n13 -->|_actionNumber=ACT_PART_IDENT| n141
n141 -->|TRUE| n144
n145 -->|OK_NSTEP| n160
n145 -->|NOK| n150
n150 -->|AUTO_STOP| n153
n153 -->|TRUE| n156
n156 -.->|PROC_SKIPPED| n232
n161 -->|TRUE| n164
n165 -->|OK| n171
n165 -.->|AUTO_STOP| n153
n173 -->|OK| n176
n176 -->|OK_NSTEP| n181
n173 -->|USERDEF1| n181
n182 -->|OK| n185
n185 -->|OK| n188
n188 -->|OK| n191
n191 -->|OK| n194
n194 -->|OK| n197
n197 -->|TRUE| n200
n200 -->|RESULT_OK| n222
n13 -->|_actionNumber=ACT_DURING_VALID| n205
n205 -->|TRUE| n208
n208 -->|OK| n211
n211 -->|TRUE| n214
n214 -->|RESULT_OK| n222
n13 -->|TRUE| n219
n219 -->|FALSE| n222
n223 -->|TRUE| n226
n227 -->|RESULT_OK| n240
n227 -->|PROC_SKIPPED| n232
n232 -->|TRUE| n240
n227 -->|TRUE| n237
n237 -->|FALSE| n240
n241 -.->|WAIT| n9
n49 --> n50
n69 --> n70
n70 --> n71
n94 --> n95
n95 --> n96
n110 --> n125
n124 --> n125
n125 --> n126
n138 --> n222
n160 --> n161
n171 --> n172
n181 --> n182
n222 --> n223
n240 --> n241
n12 --> n13
n30 --> n31
n37 --> n38
n53 --> n54
n59 --> n60
n77 --> n78
n83 --> n84
n96 --> n97
n100 --> n101
n113 --> n114
n144 --> n145
n164 --> n165
n172 --> n173
n226 --> n227
```
