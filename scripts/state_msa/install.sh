set -eu
curl -fsSL https://mmseqs.com/foldmason/foldmason-linux-avx2.tar.gz -o fm.tgz
curl -fsSL https://deb.debian.org/debian/pool/main/m/mustang/mustang_3.2.4-1_amd64.deb -o must.deb
curl -fsSL https://yanglab.qd.sdu.edu.cn/mTM-align/mTM-align.tar.bz2 -o mt.bz2
curl -fsSL https://codeload.github.com/pylelab/USalign/tar.gz/refs/heads/master -o us.tgz
sha256sum -c sources.sha256
tar xf fm.tgz
dpkg-deb -x must.deb mu
tar xf mt.bz2
make -C mTM-align-code/src -j3
tar xf us.tgz
(cd USalign-master && g++ -O3 -o USalign USalign.cpp)
python3.12 -m venv env
env/bin/pip install -r requirements.txt
