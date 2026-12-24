// Detail acara disalin dari undangan cetak. Seluruh aset disimpan lokal.
window.WEDDING = {
  theme: 'dusty-blue',
  sample: false,
  couple: {
    groom: 'Khawaritzmi Abdallah Ahmad, S.Si., M.Eng.',
    bride: 'Mariani, S.Si., M.Si.',
    groomShort: 'Khaiz',
    brideShort: 'Ani',
    groomParents:
      'Anak ketiga dari Bapak Prof. Dr. H. Ahmad Talib, M.Si. & Ibu Dra. Hj. St. Hartini Tahir, M.Pd.',
    brideParents: 'Anak kedua dari Bapak Maluddin & Ibu Almh. St. Rabiah',
  },
  date: '2027-01-24T11:00:00+08:00',
  endDate: '2027-01-24T14:00:00+08:00',
  timeZone: 'Asia/Makassar',
  timeZoneLabel: 'WITA',
  akad: {
    date: '2027-01-23T10:30:00+08:00',
    title: 'Akad & Resepsi 1',
    venue: 'Parang Labbua',
    address: 'Kel. Bulukunyi, Kec. Pol-Sel, Kab. Takalar',
    mapUrl: 'https://maps.app.goo.gl/cVMYmxBu4Debt2Rf8?g_st=ac',
  },
  events: [
    {
      title: 'Resepsi 2',
      time: '11.00 – 14.00 WITA',
      venue: 'UNHAS HOTEL & CONVENTION',
      address: 'Jl. Perintis Kemerdekaan Km 10, Kampus UNHAS Tamalanrea, Kota Makassar',
      mapUrl:
        'https://www.google.com/maps/dir/?api=1&destination=UNHAS+Hotel+%26+Convention+Makassar&destination_place_id=ChIJKRZ525T9vi0RV7I8Kqf9_iw&dir_action=navigate',
    },
  ],
  // FormSubmit mengirim konfirmasi di latar belakang. Aktifkan alamat melalui email pertama sebelum membagikan undangan.
  attendance: {
    email: 'abdallahkhawaritzmi@gmail.com',
    formUrl: 'https://kmweddinginvitation.site/',
  },
  families: {
    groom: ['Prof. Dr. H. Ahmad Talib, M.Si.', 'Dra. Hj. St. Hartini Tahir, M.Pd.'],
    bride: ['Bapak Maluddin', 'Ibu Junaedah, S.Pd.I.'],
    additional: [
      {
        name: 'Ja’faruddin, S.Pd., M.Pd., Ph.D.',
        detail: 'Ketua Jurusan Matematika, FMIPA, Universitas Negeri Makassar',
      },
      { name: 'Intifadah Alija Ahmad, S.Pd., M.Pd. dan Muhammad Nur Ilham, S.Pd., Gr.' },
      { name: 'Iftitah Annisa Ahmad, S.Pd. dan Mohammad Afandi S.Karatte, S.Pd., M.Pd., Gr.' },
      { name: 'Vashajadyah Al Fadillah Ahmad, S.T.' },
    ],
  },
  // Simpan nomor sebagai teks agar angka nol di depan tetap tersimpan.
  bankAccounts: [
    { name: 'BRI', number: '155401000942531', holder: 'Mariani' },
    {
      name: 'BNI',
      number: '0685925426',
      holder: 'Khawaritzmi Abdallah Ahmad',
      logo: 'assets/bni-logo.svg',
    },
  ],
  heroPhoto: 'assets/couple-shoes.png',
  frameImage: 'assets/floral-frame-blue.png',
  // Isi dengan foto milik Anda untuk menampilkan galeri.
  gallery: [
    {
      src: 'assets/gallery/Back-to-back chibi pair in maroon.png',
      alt: 'Khaiz dan Ani - Bersandar bersama',
    },
    { src: 'assets/gallery/Chibi Couple Seated on Chairs.png', alt: 'Khaiz dan Ani - Duduk berdua' },
    {
      src: 'assets/gallery/Chibi Couple’s Joyful Peace Sign.png',
      alt: 'Khaiz dan Ani - Senyum bahagia',
    },
    {
      src: 'assets/gallery/Mirrored L gestures in olive uniforms.png',
      alt: 'Khaiz dan Ani - Saling melengkapi',
    },
    {
      src: 'assets/gallery/Smiling Batik Couple with UNM Folders.png',
      alt: 'Khaiz dan Ani - Kenangan di UNM',
    },
    {
      src: 'assets/gallery/Standing chibi couple in black and gold.png',
      alt: 'Khaiz dan Ani - Hitam dan emas',
    },
  ],
  photosAreSamples: false,
  // Musik opsional milik Anda, hanya diputar setelah tombol ditekan.
  music: '',
  contact: { phone: '082194905095' },
};
