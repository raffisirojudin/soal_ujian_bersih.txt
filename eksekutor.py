(() => {
  const LABEL_GAMBAR_SOAL = "[ADA GAMBAR SOAL]";
  const LABEL_GAMBAR_OPSI = "[GAMBAR OPSI]";

  const rapikanSpasi = (teks) => (teks || "").replace(/\s+/g, " ").trim();

  const hurufKe = (index) => {
    let n = index;
    let hasil = "";
    do {
      hasil = String.fromCharCode(65 + (n % 26)) + hasil;
      n = Math.floor(n / 26) - 1;
    } while (n >= 0);
    return hasil;
  };

  const cekVisualNyata = (container) => {
    if (!container) return false;
    const media = Array.from(container.querySelectorAll("img, canvas, picture, svg"));
    return media.some((el) => {
      if (el.tagName.toLowerCase() === "svg") {
        const hasShape = el.querySelector("path, circle, ellipse, rect, polygon, line, polyline");
        const rect = el.getBoundingClientRect();
        return Boolean(hasShape) && Math.max(rect.width, rect.height) >= 24;
      }
      const rect = el.getBoundingClientRect();
      const natW = el.naturalWidth || rect.width || 0;
      const natH = el.naturalHeight || rect.height || 0;
      return Math.max(natW, natH) >= 24;
    });
  };

  const kandidatBlok = Array.from(
    document.querySelectorAll('[role="listitem"], .question, .que, .quiz-question, .exam-question, form fieldset')
  );

  // Ambil blok terluar dan pastikan memiliki kontrol pilihan ganda
  const blokSoal = kandidatBlok.filter((el, idx) => {
    const diDalamBlokLain = kandidatBlok.some((lain, iLain) => iLain !== idx && lain.contains(el));
    if (diDalamBlokLain) return false;
    return el.querySelectorAll('[role="radio"], [role="checkbox"], input[type="radio"], input[type="checkbox"]').length >= 2;
  });

  const daftarBlok = [];
  let nomor = 1;
  let totalSoalBergambar = 0;

  blokSoal.forEach((blok) => {
    const elemenJudul = blok.querySelector('[role="heading"], .qtext, .question-text, .prompt, legend');
    let teksSoal = elemenJudul ? rapikanSpasi(elemenJudul.innerText) : "";

    // Kumpulkan kontainer opsi terlebih dahulu agar tidak tercampur ke teks soal
    const kontrolOpsi = Array.from(
      blok.querySelectorAll('[role="radio"], [role="checkbox"], input[type="radio"], input[type="checkbox"]')
    );

    const wadahOpsiUnik = [];
    const seenWadah = new Set();

    kontrolOpsi.forEach((kontrol) => {
      const wadah =
        kontrol.closest('[role="radio"], [role="checkbox"]') ||
        kontrol.closest("label") ||
        kontrol.parentElement;
      if (wadah && !seenWadah.has(wadah)) {
        seenWadah.add(wadah);
        wadahOpsiUnik.push(wadah);
      }
    });

    if (!teksSoal) {
      // Ambil teks blok di luar opsi sebagai cadangan
      const klon = blok.cloneNode(true);
      klon.querySelectorAll('[role="radio"], [role="checkbox"], input[type="radio"], input[type="checkbox"], label')
        .forEach((n) => n.remove());
      teksSoal = rapikanSpasi(klon.innerText);
    }

    // Cek gambar di area pertanyaan (di luar opsi)
    const klonSoal = blok.cloneNode(true);
    klonSoal.querySelectorAll('[role="radio"], [role="checkbox"], input[type="radio"], input[type="checkbox"], label')
      .forEach((n) => n.remove());
    const soalAdaGambar = cekVisualNyata(klonSoal);

    if (!teksSoal && !soalAdaGambar) return;

    const opsiTerformat = [];
    const seenOpsi = new Set();
    let adaOpsiGambar = false;

    wadahOpsiUnik.forEach((wadah) => {
      let teksOpsi = rapikanSpasi(wadah.getAttribute("aria-label") || wadah.innerText || "")
        .replace(/^[A-Za-z][.)]\s+/, "")
        .trim();

      // Jika aria-label tidak ada atau terlalu pendek, gunakan innerText
      const innerRapih = rapikanSpasi(wadah.innerText || "")
        .replace(/^[A-Za-z][.)]\s+/, "")
        .trim();
      if (!teksOpsi || (innerRapih && innerRapih.length >= teksOpsi.length)) {
        teksOpsi = innerRapih;
      }

      const opsiGambar = cekVisualNyata(wadah);
      if (opsiGambar) adaOpsiGambar = true;

      if (!teksOpsi && !opsiGambar) return;

      const bagianOpsi = [
        teksOpsi || "Pilihan tanpa teks",
        opsiGambar ? LABEL_GAMBAR_OPSI : ""
      ].filter(Boolean).join(" ");

      if (!seenOpsi.has(bagianOpsi)) {
        seenOpsi.add(bagianOpsi);
        opsiTerformat.push(bagianOpsi);
      }
    });

    if (opsiTerformat.length < 2) return;

    if (soalAdaGambar || adaOpsiGambar) {
      totalSoalBergambar++;
    }

    const barisJudul = [
      teksSoal || "Pertanyaan tanpa teks",
      soalAdaGambar ? LABEL_GAMBAR_SOAL : ""
    ].filter(Boolean).join(" ");

    const barisOpsi = opsiTerformat
      .map((teks, i) => `  ${hurufKe(i)}. ${teks}`)
      .join("\n");

    daftarBlok.push(
      [
        `### Soal ${nomor}`,
        barisJudul,
        "",
        barisOpsi
      ].join("\n")
    );

    nomor++;
  });

  if (daftarBlok.length === 0) {
    console.warn("Tidak ada soal pilihan ganda yang terdeteksi.");
    return;
  }

  const output = [
    "# Daftar Soal Pilihan Ganda",
    `Jumlah soal: ${daftarBlok.length} | Soal dengan elemen gambar: ${totalSoalBergambar}`,
    "Instruksi: Jawab berurutan sesuai nomor soal dan huruf pilihan. Perhatikan label [ADA GAMBAR SOAL] dan [GAMBAR OPSI].",
    "",
    "---",
    "",
    daftarBlok.join("\n\n---\n\n")
  ].join("\n");

  const blob = new Blob([output], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "soal_ujian_bersih.txt";
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);

  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(output).catch(() => {});
  }

  console.log(`Berhasil mengekstrak ${daftarBlok.length} soal ke 'soal_ujian_bersih.txt'.`);
})();
