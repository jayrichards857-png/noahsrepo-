# finds perches where a bird would poke into something and adds them to cull.js; run again after moving anything
rm -f cull.*.json; (timeout 170 node birdclip.js --cull 5.2 6.2 7.2 11 12.5 17.9 18.3 18.8 19.4 > m1.txt 2>&1 & timeout 170 node birdclip.js --cull 19.6 20 20.6 20.75 21 21.35 > m2.txt 2>&1 & timeout 170 node birdclip.js --cull 21.5 22 22.6 23.2 32.2 32.6 33 33.7 > m3.txt 2>&1 & timeout 170 node birdclip.js --cull 23.6 24.2 25 25.6 25.9 26.6 27.3 27.9 > m4.txt 2>&1 & wait)
python3 mkcull.py
