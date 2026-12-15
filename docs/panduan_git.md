# Panduan Push Anggota

1. Clone repo (sekali saja):
   git clone https://github.com/SorhanPratama10/PROJECT_MACHINE-LEARNING.git
2. Sebelum kerja dan sebelum push:
   git pull --rebase origin main
3. Taruh file di folder masing-masing.
4. Commit dan push:
   git add <file/folder>
   git commit -m "pesan commit"
   git pull --rebase origin main
   git push origin main
5. Jangan push file .ipynb_checkpoints, __pycache__, atau zip mentah.