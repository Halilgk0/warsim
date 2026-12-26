# Kulak: sesleri yerelde dinleyen araç

Ses dosyası bilgisayardan çıkmaz; iki açık model yerelde çalışır (CLAP: metinle eşleştirme, AST: AudioSet etiketi).

Kurulum: bu klasörde `npm i @huggingface/transformers@3`; modeller `model/Xenova/larger_clap_general` ve
`model/Xenova/ast-finetuned-audioset-10-10-0.4593` (huggingface.co'dan config, tokenizer ve `onnx/*.onnx`; ~1,1 GB, git dışı).

- `etiket.cjs dosya[@baş@süre] …`: ses neye benziyor (en hızlısı).
- `olc.cjs dosya[@baş@süre] …`: çıtırtı (türev basıklığı), 50 ms oynaklık, bant payları.
- `tara.cjs dosya …`: ham kaydın hangi 2 sn'si çatırdıyor, kırpılmış mı.
- `kirp.cjs dosya …`: tavana değen örnekler.
- `is_sinav.cjs <proje kökü>` → `kulak.cjs is_sinav.json`: bilinen seslerle sınav ve benzerlik.

Oyunun içinde nasıl duyulduğu (2026-12-26; ses tek başına değil, karışımın içinde değerlendirilir):

- `sayfa.cjs <port> <uçak> <çıktı.webm> "<sahne düğmesi>" <bekle sn> '<olaylar>'`: çalışan `?jetler` sayfasının gerçek çıkışını kaydeder,
  o anki motor, art yakıcı ve rüzgâr kazançlarını yazar. Olaylar: `fuze` (çeşit), `ab` (aç, kapat), `infilak` (kameradan uzaklık, m), `dugme` (sayfadaki
  bir düğme: `Flare`), `dokum`, `bitir`.
- `sahne.cjs is.json`: aynı karışımı saniyeler içinde sayfasız çizer (döngüler, atışlar, motorun geri çekilmesi). Tarif aramak için.
- `harita.mjs --ornek=dosya@an,an,… [--goster] dosya@an …`: her bandın atıştan önceki motorun kaç dB üstüne çıktığı ve örneğe uzaklığı.
- `acilis.mjs dosya@an@etiket …`: art yakıcı gibi açılan seslerin bantlara göre yükseliş eğrisi.

Dersler: karışımda tavana yakın çalan motor, füzeye ve topa yükselecek yer bırakmaz (kuru < art yakıcı < füze, aralarında ~8 ve ~12 dB);
rüzgâr sesi motorun orta ve tizini örtüp hışırtıya çevirir; gürleme bir anda patlarsa füze top gibi duyulur, 0,1 sn'de kabarmalı; roket
çatırtısı 112 kbps mp3'te eziliyor, 160 gerekir.

Sınırı: 22 bilinen sesin 15'ini doğru adlandırır (2026-12-26). Aileleri ayırır (jet, pervane, siren, deniz), tek patlamaları
karıştırır; güzellik ölçmez. Tek başına karar vermez: ham gerçek kayıt aynı soruyla dinletilir ve fark aranır; son söz kullanıcının kulağında.
