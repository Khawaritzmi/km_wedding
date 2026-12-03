// Detail acara disalin dari undangan cetak. Seluruh aset disimpan lokal.
window.WEDDING = {
  theme: 'dusty-blue',
  sample: false,
  couple: {
    groom: 'Khawaritzmi Abdallah Ahmad, S.Si., M.Eng.',
    bride: 'Mariani, S.Si., M.Si.',
    groomShort: 'Khaiz', brideShort: 'Ani',
    groomParents: 'Anak ketiga dari Bapak Prof. Dr. H. Ahmad Talib, M.Si. & Ibu Dra. Hj. St. Hartini Tahir, M.Pd.',
    brideParents: 'Anak kedua dari Bapak Maluddin & Ibu Almh. St. Rabiah'
  },
  date: '2027-01-24T11:00:00+08:00',
  endDate: '2027-01-24T14:00:00+08:00',
  timeZone: 'Asia/Makassar', timeZoneLabel: 'WITA',
  events: [
    { title: 'Resepsi Pernikahan', time: '11.00 – 14.00 WITA', venue: 'UNHAS HOTEL & CONVENTION', address: 'Jl. Perintis Kemerdekaan Km 10, Kampus UNHAS Tamalanrea, Kota Makassar', mapUrl: 'https://www.google.com/maps/search/?api=1&query=UNHAS+Hotel+%26+Convention+Makassar' }
  ],
  location: {
    embedUrl: 'https://www.google.com/maps?q=UNHAS+Hotel+%26+Convention+Makassar&z=16&output=embed',
    directionsUrl: 'https://www.google.com/maps/dir/?api=1&destination=UNHAS+Hotel+%26+Convention+Makassar&destination_place_id=ChIJKRZ525T9vi0RV7I8Kqf9_iw&dir_action=navigate'
  },
  // FormSubmit mengirim konfirmasi di latar belakang. Aktifkan alamat melalui email pertama sebelum membagikan undangan.
  attendance: {
    email: 'abdallahkhawaritzmi@gmail.com',
    formUrl: 'https://khawaritzmi.github.io/km_wedding/'
  },
  families: {
    groom: ['Prof. Dr. H. Ahmad Talib, M.Si.', 'Dra. Hj. St. Hartini Tahir, M.Pd.'],
    bride: ['Bapak Maluddin', 'Ibu Junaedah, S.Pd.I.'],
    additional: [
      { name: 'Ja’faruddin, S.Pd., M.Pd., Ph.D.', detail: 'Ketua Jurusan Matematika, FMIPA, Universitas Negeri Makassar' },
      { name: 'Intifadah Alija Ahmad, S.Pd., M.Pd. dan Muhammad Nur Ilham, S.Pd., Gr.' },
      { name: 'Iftitah Annisa Ahmad, S.Pd. dan Mohammad Afandi S.Karatte, S.Pd., M.Pd., Gr.' },
      { name: 'Vashajadyah Al Fadillah Ahmad, S.T.' }
    ]
  },
  // Ganti XXXXXX dengan nomor asli (teks). Tombol salin aktif otomatis setelah diisi.
  bankAccounts: [
    { name: 'BNI', number: 'XXXXXX', holder: 'Khawaritzmi Abdallah Ahmad', logo: 'assets/bni-logo.svg' },
    { name: 'BNI', number: 'XXXXXX', holder: 'Mariani', logo: 'assets/bni-logo.svg' }
  ],
  heroPhoto: 'assets/couple-blue-gold.png',
  frameImage: 'assets/floral-frame-blue.png',
  // Isi dengan foto milik Anda untuk menampilkan galeri.
  gallery: [],
  photosAreSamples: false,
  // Musik opsional milik Anda, hanya diputar setelah tombol ditekan.
  music: '',
  contact: { phone: '082194905095' }
};
