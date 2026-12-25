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
  // full:start
  akad: {
    date: '2027-01-23T10:30:00+08:00',
    title: 'Akad & Resepsi 1',
    venue: 'Parang Labbua',
    address: 'Kel. Bulukunyi, Kec. Pol-Sel, Kab. Takalar',
    mapUrl: 'https://maps.app.goo.gl/cVMYmxBu4Debt2Rf8?g_st=ac',
  },
  // full:end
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
  // full:start
  // Simpan nomor sebagai teks agar angka nol di depan tetap tersimpan.
  bankAccounts: [
    { name: 'BRI', number: '155401000942531', holder: 'Mariani', logo: 'assets/bri-logo.svg' },
    {
      name: 'BNI',
      number: '0685925426',
      holder: 'Khawaritzmi Abdallah Ahmad',
      logo: 'assets/bni-logo.svg',
    },
  ],
  // full:end
  heroPhoto: 'assets/couple-watercolor.png',
  frameImage: 'assets/floral-frame-blue.png',
  // full:start
  // Urutan album: tiga potret, dua potret mengapit foto lebar, lalu dua foto lebar.
  gallery: [
    {
      src: 'assets/gallery2/Back-to-back maroon-and-white uniform duo.png',
      alt: 'Khaiz dan Ani - Bersandar dalam seragam merah putih',
    },
    {
      src: 'assets/gallery2/Faceless watercolor backpacking couple.png',
      alt: 'Khaiz dan Ani - Berdua membawa ransel',
    },
    {
      src: 'assets/gallery2/Faceless Couple in Olive Uniforms.png',
      alt: 'Khaiz dan Ani - Berpose dalam seragam hijau zaitun',
    },
    {
      src: 'assets/gallery2/Blue batik couple with university folders.png',
      alt: 'Khaiz dan Ani - Batik biru dan map universitas',
      compact: true,
    },
    {
      src: 'assets/gallery2/Batik Half-Hearts in Watercolor.png',
      alt: 'Khaiz dan Ani - Membentuk hati dengan tangan',
      wide: true,
    },
    {
      src: 'assets/gallery2/Faceless Couple Seated on Brown Chairs.png',
      alt: 'Khaiz dan Ani - Duduk berdampingan di kursi',
      compact: true,
    },
    {
      src: 'assets/gallery2/Faceless Watercolor Couple on Blue.png',
      alt: 'Khaiz dan Ani - Potret berdua dengan latar biru',
      wide: true,
    },
    {
      src: 'assets/gallery2/Watercolor couple with a flowing hijab.png',
      alt: 'Khaiz dan Ani - Potret dengan kerudung tertiup angin',
      wide: true,
    },
  ],
  photosAreSamples: false,
  // full:end
  // Musik mulai saat undangan dibuka. Kosongkan untuk menonaktifkan.
  music: 'assets/music/Sparkle_-_Your_Name_AMV_(mp3.pm).mp3',
  contact: { phone: '082194905095' },
};
