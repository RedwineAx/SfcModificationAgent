```mermaid
flowchart TD
n0(["Init"])
n3["JmpWaitForStart"]
n6["InsertHomePosSteps"]
n9["JmpCheckHomePosition"]
n12["Check_NoType"]
n18["Msg_NoType"]
n24["JI_UnlockDoor"]
n28["JI_Set_ManualMode"]
n31["Set_ManualMode"]
n36["CheckGripper"]
n42["M140ZInit"]
n114["M141ZInit"]
n46["M931ZInit"]
n49["M930ZInit"]
n52["Act_MOVE_MIDDLE"]
n55["Servo01_Setup"]
n58["Servo01_Home"]
n61["CheckGripper1"]
n67["M140ZInit1"]
n71["CheckNoHomePosWPC_01"]
n77["MsgNoHomePosWPC_01"]
n82["CheckHomePosition"]
n86["JmpSetResultOk"]
n91["MsgShowDialog"]
n97["OpenPouMonitor"]
n105["OpenHomePosInfo"]
n110["SequenceEnd"]
n13{"AltD13"}
n19{"AltD19"}
n27{"AltC27"}
n35{"AltC35"}
n37{"AltD37"}
n45{"AltC45"}
n62{"AltD62"}
n70{"AltC70"}
n72{"AltD72"}
n81{"AltC81"}
n83{"AltD83"}
n92{"AltD92"}
n104{"AltC104"}
n109{"AltC109"}

n0 -->|OK| n3
n3 -->|RUNNING| n6
n6 -->|TRUE| n9
n9 -->|TRUE| n12
n13 -->|OK| n35
n13 -->|TRUE| n18
n19 -->|NOK| n27
n19 -->|FALSE| n24
n24 -->|OK| n27
n28 -->|TRUE| n31
n31 -.->|MANUAL_MODE| n9
n37 -->|OK| n45
n37 -->|TRUE| n42
n42 -->|OK_NSTEP| n114
n114 -->|OK_NSTEP| n45
n46 -->|OK_NSTEP| n49
n49 -->|OK_NSTEP| n52
n52 -->|OK| n55
n55 -->|TRUE| n58
n58 -->|OK| n61
n62 -->|OK| n70
n62 -->|TRUE| n67
n67 -->|OK_NSTEP| n70
n72 -->|OK| n81
n72 -->|TRUE| n77
n77 -.->|NOK| n24
n83 -->|HOME_POS| n86
n86 -->|TRUE| n109
n83 -->|NO_HOME_POS| n91
n92 -->|USERDEF1| n104
n92 -->|USERDEF2| n97
n97 -.->|OK| n9
n92 -.->|JUMP1| n9
n105 -.->|OK| n9
n110 -.->|WAIT| n3
n27 --> n28
n35 --> n36
n45 --> n46
n70 --> n71
n81 --> n82
n104 --> n105
n109 --> n110
n12 --> n13
n18 --> n19
n36 --> n37
n61 --> n62
n71 --> n72
n82 --> n83
n91 --> n92
```
