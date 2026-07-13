PIXEL DESKTOP PET v6

YENİLİKLER
- Aşk kedisine özel güvenlik eklendi:
  * İlk kullanımda sevgilinin adı/hitap şekli girilir.
  * Aşk kedisinin sabit şifresi: 232345
  * Aşk kedisini seçerken bu şifre sorulur.
- Aşk kedisi konuşmalarında sevgilinin adı geçer.
- Aşk kedisinde küçük uçan kalp efektleri eklendi.
- Sağ tık menüsünde "Aşk kedisi ayarları" ile sevgilinin adı güncellenebilir.
- Önceki tüm karakterler korunur: turuncu kedi, siyah-beyaz kedi, kurt, ayı, inek, aşk kedisi.

KULLANIM
1) ZIP içeriğini çıkar.
2) Kaynak koddan çalıştırmak için:
   python -m pip install -r requirements.txt
   python desktop_cat.py
3) Windows'ta hızlı başlatmak için RUN.bat dosyasına çift tıkla.
4) EXE üretmek için BUILD_WINDOWS_EXE.bat dosyasını çalıştır.

AŞK KEDİSİ
- Sağ tık > Karakter seç > Aşk kedisi
- İlk seçimde sevgilinin adını ister.
- Her seçimde sabit şifre 232345 istenir.
- Çift tıklayınca romantik mesaj verir ve kalpler çıkar.

TELEFONDAN EXE OLUŞTURMA (GITHUB ACTIONS)
1) GitHub'da yeni bir repository oluştur.
2) Bu klasörün içindeki tüm dosyaları repository'ye yükle.
3) Actions sekmesine gir.
4) Build Windows EXE iş akışını aç.
5) Run workflow düğmesine bas.
6) İşlem bitince aynı sayfadaki Artifacts bölümünden PixelDesktopCat-Windows paketini indir.
7) İçinde PixelDesktopCat.exe ve PixelDesktopCat_Portable.zip bulunur.
