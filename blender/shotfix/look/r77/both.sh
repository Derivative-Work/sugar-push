#!/bin/bash
# both.sh : two lanes in one cage: the trimmed renders of the eight shots already traced, and the trace of the rest
cd /home/antiai-aiclub/Projects/sugar-push; export L=1; X=scratch/m5_review/r77
$X/keeptest.sh tr1 S8.2=4600 S9.1=5000 S7.2=4110 S5.5=2650 S4.2=1550 S6.2=3180 S6.4=3480 S2.2=570 & 
$X/trace.sh tr2 S12.3=7450 S11.6=6700 S9.8=5570 S12.2a=7300 S11.1=6300 S11.1:6=6300 S3.1=1120 S4.7a=2130 S1.1=80 S1.3=280 S1.2=200 & wait
