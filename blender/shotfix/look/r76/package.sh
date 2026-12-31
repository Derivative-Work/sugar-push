#!/bin/bash
# package.sh: the release's files in renders/release/ (nothing is uploaded): the picked thumbnail, captions and Shorts, the audio, every generated still and take, and Codex's models and drawings; each file under GitHub's 2 GiB
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/release; mkdir -p $O; T="tar --owner=0 --group=0 --numeric-owner --sort=name -cf"
cp renders/thumbnails/C1.jpg $O/sugar-push_thumbnail.jpg; cp subtitles/sugar-push.en.srt $O/; for s in push door nobody; do cp renders/shorts/sugar-push_short_$s.{mp4,srt} $O/; done
# the phone's stem stays out (Pixabay's licence: not by itself), and so do the audio checks, which are cut from the mix
$T $O/inputs-audio.tar --exclude='Phone.aif' audio/stems audio/track/sugar-push-draft.wav audio/track/sugar-push-master-2026-12-31.wav audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav &
$T $O/takes-m4.tar assets/gen/m4 assets/gen/tex & wait
L=$(mktemp -d); ls -d assets/gen/m5/look/* | awk -v l=$L '{split($0,p,"/"); s=p[5]; n=s; sub(/^S/,"",n); sub(/[^0-9].*/,"",n); print > l "/" (n+0<=5 ? "a" : "b")}'
$T $O/takes-m5-look-s1-s5.tar -T $L/a & $T $O/takes-m5-look-s6-s12.tar -T $L/b & wait
$T $O/takes-m5-tests-1.tar assets/gen/m5/looktest3 & $T $O/takes-m5-tests-2.tar $(ls -d assets/gen/m5/* | grep -v "/look$\|/looktest3$") & wait
(cd scratch/codex/look55 && tar --owner=0 --group=0 --numeric-owner --sort=name --transform 's,^,codex/,' -cf ../../../$O/takes-codex.tar BRIEF.md out coat_v2 bridge/BRIEF.md bridge/NOTES*.md bridge/out)
cd $O; ls sugar-push* *.tar | xargs -P 8 -n 1 sha256sum | sort -k2 > SHA256SUMS; ls -la | awk '{print $5,$9}'; for t in *.tar; do echo "$t $(tar tf $t | grep -vc '/$') files"; done; find . -size +2000M | sed 's/^/TOO BIG /'
echo "PACKAGE DONE"
