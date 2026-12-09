# Written by tools/level.py: each level finished with every star.

run "level 1: Small Steps" level-1.scene \
    "wait:0.3 place:hero=-2.030,-1.703 wait:0.4 place:hero=2.421,1.078 wait:0.3 key:Space wait:1.6 place:hero=5.600,3.250 wait:0.4 place:hero=7.107,0.929 wait:0.3 key:Space wait:1.6 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 2: First Flight" level-2.scene \
    "wait:0.3 place:hero=-2.757,0.486 wait:0.4 place:hero=2.171,1.520 wait:0.4 key:Space wait:0.2 hold:D wait:0.5000 release:D key:Space wait:1.60 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 3: In the Way" level-3.scene \
    "wait:0.3 place:hero=-1.992,-1.671 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:D wait:0.5000 release:D key:Space wait:1.98 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 4: Stepping Stones" level-4.scene \
    "wait:0.3 place:hero=2.302,-0.838 wait:0.4 key:Space wait:0.2 key:Space wait:0.90 place:hero=5.542,-5.131 wait:0.4 place:hero=8.530,-0.797 wait:0.4 key:Space wait:0.2 hold:D wait:0.2833 release:D key:Space wait:1.72 expect:won=1 expect:stars=3 wait:1.5 shot key:N wait:0.3 expect:scene=level-68.scene"
run "level 5: Wrong Way" level-5.scene \
    "wait:0.3 place:hero=-2.000,0.000 wait:0.4 place:hero=0.000,-1.850 wait:0.4 key:Space wait:0.2 hold:D wait:0.8333 release:D key:Space wait:5.30 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 6: Slingshot" level-6.scene \
    "wait:0.3 place:hero=-2.255,-0.821 wait:0.4 place:hero=1.125,1.949 wait:0.4 key:Space wait:0.2 hold:D wait:0.0833 release:D key:Space wait:3.93 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 7: Boomerang" level-7.scene \
    "wait:0.3 place:hero=-2.443,-0.889 wait:0.4 place:hero=2.302,0.838 wait:0.4 key:Space wait:0.2 hold:A wait:0.5000 release:A key:Space wait:5.52 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 8: S-Bend" level-8.scene \
    "wait:0.3 place:hero=-1.839,-1.543 wait:0.4 place:hero=2.114,0.770 wait:0.4 key:Space wait:0.2 hold:D wait:0.9667 release:D key:Space wait:3.48 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 9: Long Way Round" level-9.scene \
    "wait:0.3 place:hero=-1.543,-1.839 wait:0.4 place:hero=1.125,1.949 wait:0.4 key:Space wait:0.2 hold:A wait:0.3333 release:A key:Space wait:5.32 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 10: Sun Dance" level-10.scene \
    "wait:0.3 place:hero=-1.543,-1.839 wait:0.4 place:hero=2.216,0.391 wait:0.4 key:Space wait:0.2 hold:D wait:0.9333 release:D key:Space wait:2.20 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 11: Between Fires" level-11.scene \
    "wait:0.3 place:hero=-1.992,-1.671 wait:0.4 place:hero=2.220,1.035 wait:0.4 key:Space wait:0.2 hold:D wait:0.7333 release:D key:Space wait:1.97 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 12: Moving Target" level-12.scene \
    "wait:0.3 place:hero=-2.443,-0.889 wait:0.4 place:hero=2.302,0.838 wait:0.4 key:Space wait:0.2 hold:D wait:0.1333 release:D key:Space wait:1.27 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 13: More Power" level-13.scene \
    "wait:0.3 place:hero=-0.486,-2.757 wait:0.4 place:hero=1.325,2.295 wait:0.4 key:Space wait:0.2 hold:E wait:1.1667 release:E key:Space wait:1.15 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 14: Escape" level-14.scene \
    "wait:0.3 place:hero=-1.685,-1.414 wait:0.4 place:hero=1.926,0.701 wait:0.4 key:Space wait:0.2 hold:D wait:0.1000 release:D hold:E wait:1.6667 release:E key:Space wait:2.38 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 15: Easy Does It" level-15.scene \
    "wait:0.3 place:hero=-1.671,-1.992 wait:0.4 place:hero=1.225,2.122 wait:0.4 key:Space wait:0.2 hold:D wait:0.3333 release:D hold:Q wait:0.7000 release:Q key:Space wait:6.70 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 16: Excuse Me" level-16.scene \
    "wait:0.3 place:hero=-0.486,2.757 wait:0.4 place:hero=-1.800,-2.145 wait:0.4 place:hero=6.775,2.035 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=2.650,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.2333 release:A key:Space wait:2.07 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 17: Bend It" level-17.scene \
    "wait:0.3 place:hero=-0.000,-2.800 wait:0.4 place:hero=2.425,1.400 wait:0.4 place:hero=-2.490,-0.906 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=0.000,2.650 wait:0.4 key:Space wait:0.2 key:Space wait:2.07 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 18: Bridge" level-18.scene \
    "wait:0.3 place:hero=8.379,2.255 wait:0.4 place:hero=-1.992,-1.671 wait:0.4 place:hero=-2.122,1.225 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=10.325,1.949 wait:0.4 key:Space wait:0.2 hold:D wait:0.6667 release:D key:Space wait:1.12 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 19: Come Here" level-19.scene \
    "wait:0.3 place:hero=-0.425,-2.413 wait:0.4 place:hero=-2.302,-0.838 wait:0.4 place:hero=-1.732,1.732 wait:0.4 key:Space wait:1.8 place:hero=0.838,2.302 wait:0.4 key:Space wait:0.9 place:hero=2.367,0.634 wait:0.4 hold:D key:Space wait:1.0 release:D wait:0.4 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 20: Ride Along" level-20.scene \
    "wait:0.3 place:hero=7.922,10.200 wait:0.4 place:hero=11.200,11.078 wait:0.4 place:hero=1.125,1.949 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=11.125,7.051 wait:0.4 key:Space wait:0.2 hold:D wait:0.1500 release:D key:Space wait:1.57 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 21: Switcheroo" level-21.scene \
    "wait:0.3 place:hero=1.300,-2.252 wait:0.4 place:hero=2.252,1.300 wait:0.4 place:hero=-2.122,-1.225 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 key:Space wait:1.05 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 22: Trading Places" level-22.scene \
    "wait:0.3 place:hero=2.122,1.225 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=-0.400,-6.950 wait:0.4 key:Space wait:0.2 key:Space wait:1.13 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 23: Not Yet" level-23.scene \
    "wait:0.3 place:hero=1.400,-2.425 wait:0.4 place:hero=0.000,2.650 wait:0.4 key:Space wait:0.2 key:Space wait:2.02 place:hero=7.000,14.200 wait:0.4 place:hero=8.926,12.701 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=7.000,9.950 wait:0.4 key:Space wait:0.2 hold:D wait:1.4833 release:D key:Space wait:1.87 expect:won=1 expect:stars=4 wait:1.5 shot"
run "level 24: Sunny Side" level-24.scene \
    "wait:0.3 place:hero=-2.252,1.300 wait:0.4 place:hero=2.252,1.300 wait:0.4 place:hero=1.225,-2.122 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 key:Space wait:5.28 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 25: Off Switch" level-25.scene \
    "wait:0.3 place:hero=-1.671,-1.992 wait:0.4 place:hero=-1.877,1.575 wait:0.4 key:Space wait:0.2 place:hero=2.387,0.551 wait:0.4 key:Space wait:0.2 key:Space wait:2.02 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 26: On Switch" level-26.scene \
    "wait:0.3 place:hero=-1.543,-1.839 wait:0.4 place:hero=-1.949,1.125 wait:0.4 key:Space wait:0.2 place:hero=1.446,1.724 wait:0.4 key:Space wait:0.2 key:Space wait:3.27 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 27: Both Ways" level-27.scene \
    "wait:0.3 place:hero=1.446,1.724 wait:0.4 key:Space wait:0.2 key:Space wait:3.28 place:hero=5.248,-9.067 wait:0.4 place:hero=4.074,-6.299 wait:0.4 key:Space wait:0.2 place:hero=7.926,-6.299 wait:0.4 key:Space wait:0.2 hold:D wait:0.0333 release:D key:Space wait:2.00 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 28: Doorbell" level-28.scene \
    "wait:0.3 place:hero=2.425,1.400 wait:0.4 place:hero=-1.800,-2.145 wait:0.4 place:hero=0.000,2.650 wait:0.4 key:Space wait:0.2 key:Space wait:1.25 wait:1.7 key:S wait:0.3 place:hero=0.000,2.650 wait:0.4 key:Space wait:0.2 key:Space wait:2.22 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 29: Ding Dong" level-29.scene \
    "wait:0.3 place:hero=-1.671,-1.992 wait:0.4 place:hero=-1.300,2.252 wait:0.4 place:hero=2.387,0.551 wait:0.4 key:Space wait:0.2 key:Space wait:1.07 wait:1.7 key:S wait:0.3 place:hero=2.387,0.551 wait:0.4 key:Space wait:0.2 key:Space wait:2.02 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 30: Knock Knock" level-30.scene \
    "wait:0.3 place:hero=-2.443,-0.889 wait:0.4 place:hero=2.252,-1.300 wait:0.4 place:hero=2.252,1.300 wait:0.4 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 key:Space wait:0.87 wait:1.7 key:S wait:0.3 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 key:Space wait:1.58 wait:1.7 key:S wait:0.3 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 key:Space wait:1.52 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 31: Thin Ice" level-31.scene \
    "wait:0.3 place:hero=2.302,0.838 wait:0.4 key:Space wait:0.2 key:Space wait:0.90 place:hero=5.542,5.131 wait:0.4 place:hero=8.530,0.797 wait:0.4 key:Space wait:0.2 hold:A wait:0.2833 release:A key:Space wait:1.72 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 32: Spare Part" level-32.scene \
    "wait:0.3 place:hero=-2.631,-0.958 wait:0.4 place:hero=5.125,-4.856 wait:0.4 place:hero=2.171,1.520 wait:0.4 key:Space wait:0.2 hold:D wait:0.5000 release:D key:Space wait:1.75 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 33: Bring a Spare" level-33.scene \
    "wait:0.3 place:hero=-2.302,-0.838 wait:0.4 place:hero=2.413,-0.425 wait:0.4 key:Space wait:0.2 hold:D wait:0.3333 release:D key:Space wait:1.18 place:hero=7.179,-5.255 wait:0.4 place:hero=9.949,-1.875 wait:0.4 key:Space wait:0.2 key:Space wait:1.22 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 34: Stranded" level-34.scene \
    "wait:0.3 place:hero=2.413,0.425 wait:0.4 key:Space wait:0.2 key:Space wait:1.10 place:hero=10.078,0.300 wait:0.4 place:hero=7.230,-0.614 wait:0.4 place:hero=8.770,3.614 wait:0.4 key:Space wait:0.2 hold:A wait:0.3333 release:A key:Space wait:1.22 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 35: Detour" level-35.scene \
    "wait:0.3 place:hero=1.877,1.575 wait:0.4 key:Space wait:0.2 hold:A wait:0.2333 release:A key:Space wait:1.28 place:hero=8.100,7.905 wait:0.4 place:hero=5.975,7.775 wait:0.4 place:hero=8.775,4.975 wait:0.4 key:Space wait:0.2 hold:A wait:0.0833 release:A key:Space wait:1.40 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 36: Stuck Together" level-36.scene \
    "wait:0.3 place:hero=-1.575,-1.877 wait:0.4 place:hero=2.302,0.838 wait:0.4 key:Space wait:0.2 hold:A wait:0.2500 release:A key:Space wait:1.32 place:hero=6.745,3.179 wait:0.4 place:hero=7.554,5.724 wait:0.4 place:hero=11.250,4.000 wait:0.4 key:Space wait:0.2 hold:D wait:0.2833 release:D key:Space wait:2.48 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 37: Round Trip" level-37.scene \
    "wait:0.3 place:hero=-1.839,-1.543 wait:0.4 place:hero=1.446,1.724 wait:0.4 key:Space wait:0.2 hold:D wait:0.2667 release:D key:Space wait:1.17 place:hero=5.075,6.602 wait:0.4 place:hero=7.417,3.811 wait:0.4 key:Space wait:0.2 key:Space wait:1.22 place:hero=11.367,-1.738 wait:0.4 place:hero=13.189,1.417 wait:0.4 key:Space wait:0.2 hold:D wait:0.3167 release:D key:Space wait:1.15 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 38: Ship in a Bottle" level-38.scene \
    "wait:0.3 place:hero=-0.000,-1.900 wait:0.4 place:hero=1.516,0.875 wait:0.4 key:Space wait:0.2 hold:D wait:0.6667 release:D key:Space wait:2.28 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 39: Mail Slot" level-39.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.122,1.225 wait:0.4 key:Space wait:0.2 hold:D wait:0.5500 release:D key:Space wait:1.42 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 40: Nesting Dolls" level-40.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.122,1.225 wait:0.4 key:Space wait:0.2 hold:D wait:0.6667 release:D key:Space wait:1.50 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 41: Inside Job" level-41.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.122,1.225 wait:0.4 key:Space wait:0.2 hold:D wait:0.5500 release:D key:Space wait:1.43 wait:1.7 key:S wait:0.3 place:hero=2.122,1.225 wait:0.4 key:Space wait:0.2 hold:A wait:0.2333 release:A key:Space wait:10.75 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 42: Big Gulp" level-42.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:1.48 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.9000 release:A key:Space wait:1.92 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.8167 release:A key:Space wait:1.82 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.1333 release:A key:Space wait:1.78 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 43: Minefield" level-43.scene \
    "wait:0.3 place:hero=-1.839,-1.543 wait:0.4 place:hero=1.724,1.446 wait:0.4 key:Space wait:0.2 hold:A wait:0.1167 release:A key:Space wait:3.92 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 44: Waiting Room" level-44.scene \
    "wait:0.3 place:hero=-0.889,-2.443 wait:0.4 place:hero=1.732,1.732 wait:0.4 key:Space wait:0.2 hold:A wait:0.6167 release:A key:Space wait:1.38 place:hero=3.300,11.305 wait:0.4 place:hero=6.450,9.400 wait:0.4 key:Space wait:0.2 hold:D wait:0.8000 release:D key:Space wait:1.63 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 45: Turntable" level-45.scene \
    "wait:0.3 place:hero=-0.889,-2.443 wait:0.4 place:hero=1.732,1.732 wait:0.4 key:Space wait:0.2 hold:D wait:1.0500 release:D key:Space wait:1.38 place:hero=9.387,-3.172 wait:0.4 key:Space wait:0.2 key:Space wait:1.18 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 46: Shark!" level-46.scene \
    "wait:0.3 place:hero=0.000,2.600 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:D wait:0.1333 release:D key:Space wait:1.83 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 47: Lure" level-47.scene \
    "wait:0.3 place:hero=-0.889,-2.443 wait:0.4 place:hero=-1.225,2.122 wait:0.4 key:Space wait:0.2 hold:D wait:0.9667 release:D key:Space wait:1.35 place:hero=0.000,11.505 wait:0.4 place:hero=3.150,9.600 wait:0.4 key:Space wait:0.2 hold:D wait:0.6667 release:D key:Space wait:2.25 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 48: Last Bus" level-48.scene \
    "wait:0.3 place:hero=0.000,2.600 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.413,0.425 wait:0.4 key:Space wait:0.2 key:Space wait:1.70 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 49: Hop To It" level-49.scene \
    "wait:0.3 place:hero=-1.839,-1.543 wait:0.4 place:hero=1.446,1.724 wait:0.4 key:Space wait:0.2 hold:D wait:0.2667 release:D key:Space wait:1.17 place:hero=7.417,3.811 wait:0.4 key:Space wait:0.2 key:Space wait:1.22 place:hero=13.189,1.417 wait:0.4 key:Space wait:0.2 hold:D wait:0.3167 release:D key:Space wait:1.15 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 50: Tick Tock" level-50.scene \
    "wait:0.3 place:hero=2.302,-0.838 wait:0.4 key:Space wait:0.2 hold:D wait:1.4167 release:D key:Space wait:2.32 place:hero=8.530,-0.797 wait:0.4 key:Space wait:0.2 hold:D wait:0.2833 release:D key:Space wait:1.72 expect:won=1 expect:stars=1 wait:1.5 shot"
run "level 51: Express" level-51.scene \
    "wait:0.3 place:hero=-0.486,2.757 wait:0.4 place:hero=6.775,2.035 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=2.650,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.2333 release:A key:Space wait:2.07 expect:won=1 expect:stars=2 wait:1.5 shot"
run "level 52: Shortcut" level-52.scene \
    "wait:0.3 place:hero=-2.443,-0.889 wait:0.4 place:hero=2.252,-1.300 wait:0.4 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 hold:D wait:0.7333 release:D key:Space wait:1.42 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 53: Event Horizon" level-53.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:D wait:0.9667 release:D key:Space wait:2.60 expect:won=1 expect:stars=2 wait:1.5 shot"
run "level 54: Hairpin" level-54.scene \
    "wait:0.3 place:hero=-1.300,2.252 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.7833 release:A key:Space wait:5.40 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 55: Spaghetti Junction" level-55.scene \
    "wait:0.3 place:hero=-0.451,-2.561 wait:0.4 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 hold:D wait:0.5167 release:D key:Space wait:8.40 expect:won=1 expect:stars=2 wait:1.5 shot"
run "level 56: Peekaboo" level-56.scene \
    "wait:0.3 place:hero=1.992,1.671 wait:0.4 place:hero=-0.451,-2.561 wait:0.4 place:hero=-2.302,0.838 wait:0.4 key:Space wait:0.2 hold:D wait:0.0167 release:D key:Space wait:1.53 wait:1.7 key:S wait:0.3 place:hero=-2.302,0.838 wait:0.4 key:Space wait:0.2 hold:D wait:0.0167 release:D key:Space wait:1.53 wait:1.7 key:S wait:0.3 place:hero=-2.302,0.838 wait:0.4 key:Space wait:0.2 hold:D wait:0.0167 release:D key:Space wait:1.53 wait:1.7 key:S wait:0.3 place:hero=-2.302,0.838 wait:0.4 key:Space wait:0.2 hold:A wait:0.0833 release:A key:Space wait:1.77 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 57: Trampoline" level-57.scene \
    "wait:0.3 place:hero=-2.443,-0.889 wait:0.4 place:hero=2.252,-1.300 wait:0.4 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 hold:E wait:0.1000 release:E key:Space wait:2.72 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 58: Boing!" level-58.scene \
    "wait:0.3 place:hero=2.252,1.300 wait:0.4 place:hero=0.000,2.450 wait:0.4 key:Space wait:0.2 hold:Q wait:0.5667 release:Q key:Space wait:3.68 expect:won=1 expect:stars=2 wait:1.5 shot"
run "level 59: Force Field" level-59.scene \
    "wait:0.3 place:hero=-1.992,-1.671 wait:0.4 place:hero=1.225,2.122 wait:0.4 key:Space wait:0.2 hold:D wait:0.2000 release:D key:Space wait:1.43 place:hero=6.050,9.819 wait:0.4 place:hero=4.025,9.689 wait:0.4 key:Space wait:0.2 place:hero=6.832,7.333 wait:0.4 key:Space wait:0.2 hold:D wait:0.0833 release:D key:Space wait:2.18 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 60: Bouncer" level-60.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:1.48 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.9000 release:A key:Space wait:1.92 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.8000 release:A key:Space wait:1.80 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.1333 release:A key:Space wait:1.78 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 61: Kickback" level-61.scene \
    "wait:0.3 place:hero=0.000,2.850 wait:0.4 key:Space wait:0.2 key:Space wait:1.37 wait:1.7 place:hero=1.905,11.100 wait:0.4 place:hero=-1.905,11.100 wait:0.4 place:hero=0.000,7.950 wait:0.4 key:Space wait:0.2 hold:A wait:0.5333 release:A key:Space wait:5.42 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 62: Push Off" level-62.scene \
    "wait:0.3 place:hero=-5.075,-5.398 wait:0.4 key:Space wait:0.2 hold:D wait:0.1667 release:D key:Space wait:1.53 wait:1.7 place:hero=-1.300,2.252 wait:0.4 place:hero=-1.300,-2.252 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:1.92 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 63: Ping Pong" level-63.scene \
    "wait:0.3 place:hero=2.250,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:1.07 wait:1.7 place:hero=6.475,-2.641 wait:0.4 key:Space wait:0.2 hold:D wait:0.4000 release:D key:Space wait:1.50 wait:1.7 place:hero=2.114,-7.230 wait:0.4 key:Space wait:0.2 hold:D wait:0.3000 release:D key:Space wait:6.90 wait:1.7 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 64: Flinch" level-64.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:1.48 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:1.3500 release:A key:Space wait:3.48 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:D wait:0.8833 release:D key:Space wait:1.90 wait:1.7 key:S wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.8000 release:A key:Space wait:2.82 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 65: Tailwind" level-65.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:2.92 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 66: Crosswind" level-66.scene \
    "wait:0.3 place:hero=-0.451,2.561 wait:0.4 place:hero=-0.889,-2.443 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:Q wait:0.2500 release:Q key:Space wait:3.45 expect:won=1 expect:stars=3 wait:1.5 shot"
run "level 67: Headwind" level-67.scene \
    "wait:0.3 place:hero=-2.443,-0.889 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:1.0333 release:A key:Space wait:2.67 place:hero=8.000,10.000 wait:0.4 place:hero=9.308,6.692 wait:0.4 key:Space wait:0.2 hold:A wait:0.4333 release:A key:Space wait:3.02 expect:won=1 expect:stars=3 wait:1.5 shot key:N wait:0.3 expect:scene=level-69.scene"
run "level 68: Shift the Sky" level-68.scene \
    "wait:0.3 place:hero=1.685,2.236 wait:0.4 place:hero=2.197,1.482 wait:0.4 key:Space wait:0.2 wait:1.7 place:hero=0.000,2.650 wait:0.4 key:Space wait:0.2 key:Space wait:2.07 expect:won=1 expect:stars=3 wait:1.5 shot key:N wait:0.3 expect:scene=level-5.scene"
run "level 69: Home at Last" level-69.scene \
    "wait:0.3 place:hero=1.099,2.356 wait:0.4 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:2.70 place:hero=13.462,1.183 wait:0.4 place:hero=14.126,1.874 wait:0.4 place:hero=16.000,2.650 wait:0.4 key:Space wait:0.2 key:Space wait:0.98 wait:1.7 key:S wait:0.3 place:hero=16.000,2.650 wait:0.4 key:Space wait:0.2 key:Space wait:2.10 expect:won=1 expect:stars=3 wait:1.5 shot expect:rescued=1 click:next-button wait:0.4 expect:scene=title.scene"
