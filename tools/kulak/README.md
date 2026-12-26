# Kulak: sesleri yerelde dinleyen araç

Ses dosyası bilgisayardan çıkmaz; iki açık model yerelde çalışır (CLAP: metinle eşleştirme, AST: AudioSet etiketi).

Kurulum: bu klasörde `npm i @huggingface/transformers@3`; modeller `model/Xenova/larger_clap_general` ve
`model/Xenova/ast-finetuned-audioset-10-10-0.4593` (huggingface.co'dan config, tokenizer ve `onnx/*.onnx`; ~1,1 GB, git dışı).

- `etiket.cjs dosya[@baş@süre] …`: ses neye benziyor (en hızlısı).
- `olc.cjs dosya[@baş@süre] …`: çıtırtı (türev basıklığı), 50 ms oynaklık, bant payları.
- `tara.cjs dosya …`: ham kaydın hangi 2 sn'si çatırdıyor, kırpılmış mı.
- `kirp.cjs dosya …`: tavana değen örnekler.
- `is_sinav.cjs <proje kökü>` → `kulak.cjs is_sinav.json`: bilinen seslerle sınav ve benzerlik.

Sınırı: 22 bilinen sesin 15'ini doğru adlandırır (2026-12-26). Aileleri ayırır (jet, pervane, siren, deniz), tek patlamaları
karıştırır; güzellik ölçmez. Tek başına karar vermez: ham gerçek kayıt aynı soruyla dinletilir ve fark aranır; son söz kullanıcının kulağında.
