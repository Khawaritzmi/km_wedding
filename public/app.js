/* Static, dependency-free invitation. Owner settings: config.js. */
(() => {
  'use strict';
  const c = window.WEDDING;
  // Both invitation paths load this script from the same site directory.
  const siteRoot = new URL('.', document.currentScript.src);
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => document.querySelectorAll(s);
  // A fresh visit always opens on the cover; the button unlocks the other pages.
  history.scrollRestoration = 'manual';
  if (location.hash) history.replaceState(null, '', location.pathname + location.search);
  window.scrollTo({ top: 0, behavior: 'instant' });
  const setText = (s, value) =>
    $$(s).forEach((el) => {
      el.textContent = value;
    });
  const token = new URLSearchParams(location.search).get('guest') || '';
  const validToken = /^[a-f0-9]{32}$/.test(token);
  let toastTimer;
  const safeUrl = (value) => {
    const u = new URL(value, siteRoot);
    if (!['http:', 'https:'].includes(u.protocol)) throw new Error('URL tidak valid');
    return u.href;
  };
  const make = (tag, className, content) => {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (content !== undefined) el.textContent = content;
    return el;
  };
  function notify(message) {
    $('#toast').textContent = message;
    $('#toast').classList.add('visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => $('#toast').classList.remove('visible'), 4000);
  }
  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      const box = make('textarea');
      box.value = text;
      box.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
      document.body.append(box);
      box.select();
      const ok = document.execCommand('copy');
      box.remove();
      return ok;
    }
  }
  function download(filename, content, type) {
    const url = URL.createObjectURL(new Blob([content], { type }));
    const a = make('a');
    a.href = url;
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function imageFallback(img) {
    img.addEventListener(
      'error',
      () => {
        const fallback = make('div', 'image-fallback', 'Foto akan segera hadir');
        img.replaceWith(fallback);
      },
      { once: true },
    );
  }
  function formatDate(options) {
    return new Intl.DateTimeFormat('id-ID', { timeZone: c.timeZone, ...options }).format(
      new Date(c.date),
    );
  }
  document.documentElement.dataset.theme = 'dusty-blue';
  document.title = `${c.couple.groomShort} & ${c.couple.brideShort} — Undangan Pernikahan`;
  setText('[data-groom-short]', c.couple.groomShort);
  setText('[data-bride-short]', c.couple.brideShort);
  setText('#groom-full', c.couple.groom);
  setText('#bride-full', c.couple.bride);
  setText('#groom-parents', c.couple.groomParents);
  setText('#bride-parents', c.couple.brideParents);
  setText(
    '.cover-date',
    formatDate({ weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }),
  );
  setText(
    '.keepsake-date',
    formatDate({ weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).toUpperCase(),
  );
  setText('.keepsake-venue', c.events[0].venue + ' · Makassar');
  setText('.footer-year', formatDate({ year: 'numeric' }));
  $('#hero-photo').src = safeUrl(c.heroPhoto);
  $('#hero-photo').alt =
    `Ilustrasi ${c.couple.groomShort} dan ${c.couple.brideShort} dengan busana adat Bugis biru dan emas`;
  imageFallback($('#hero-photo'));
  for (const side of ['groom', 'bride']) {
    c.families[side].forEach((name) => $(`#${side}-hosts`).append(make('p', '', name)));
  }
  c.families.additional.forEach((host) => {
    const line = make('p', '', host.name);
    if (host.detail) line.append(make('small', '', host.detail));
    $('#additional-hosts').append(line);
  });
  function saveEvent(event, isAkad) {
    const esc = (s) =>
      String(s)
        .replaceAll('\\', '\\\\')
        .replaceAll('\n', '\\n')
        .replaceAll(',', '\\,')
        .replaceAll(';', '\\;');
    const utc = (d) =>
      new Date(d)
        .toISOString()
        .replace(/[-:]/g, '')
        .replace(/\.\d{3}/, '');
    // Fold by UTF-8 octets so long Indonesian names remain valid iCalendar.
    const fold = (line) => {
      const parts = [];
      let current = '';
      let size = 0;
      for (const ch of line) {
        const bytes = new TextEncoder().encode(ch).length;
        if (size + bytes > 73) {
          parts.push(current);
          current = ' ';
          size = 1;
        }
        current += ch;
        size += bytes;
      }
      parts.push(current);
      return parts.join('\r\n');
    };
    const dates = ['DTSTART:' + utc(event.date)];
    if (event.endDate) dates.push('DTEND:' + utc(event.endDate));
    const lines = [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'PRODID:-//KM Wedding//ID',
      'CALSCALE:GREGORIAN',
      'BEGIN:VEVENT',
      'UID:km-wedding-' + (isAkad ? event.date.slice(0, 10) : utc(event.date)) + '@invitation.local',
      'DTSTAMP:' + utc(new Date()),
      ...dates,
      'SUMMARY:' + esc(event.title + ' - ' + c.couple.groomShort + ' & ' + c.couple.brideShort),
      'LOCATION:' + esc(event.venue + ', ' + event.address),
      'URL:' + safeUrl(event.mapUrl),
      'END:VEVENT',
      'END:VCALENDAR',
    ];
    download(
      isAkad ? 'akad-takalar.ics' : 'pernikahan-khawaritzmi-mariani.ics',
      lines.map(fold).join('\r\n') + '\r\n',
      'text/calendar;charset=utf-8',
    );
    notify('Undangan kalender diunduh.');
  }

  function renderEvent(section, event, isAkad) {
    section.append($('#event-template').content.cloneNode(true));
    const find = (selector) => section.querySelector(selector);
    const date = new Date(event.date);
    const format = (options) =>
      new Intl.DateTimeFormat('id-ID', { timeZone: c.timeZone, ...options }).format(date);
    find('.eyebrow').textContent = isAkad ? 'TAKALAR' : 'MAKASSAR';
    find('h2').id = section.getAttribute('aria-labelledby');
    find('h2').append(isAkad ? 'Akad ' : 'Janji dalam ', make('em', '', isAkad ? 'nikah.' : 'cinta.'));
    find('.invitation-copy').textContent = isAkad
      ? 'Insya Allah, akad dan resepsi pertama kami akan dilaksanakan pada:'
      : 'Insya Allah, resepsi pernikahan kami akan dilaksanakan pada:';
    find('.date-day').textContent = format({ day: '2-digit' });
    find('.date-month').textContent = format({ month: 'long', year: 'numeric' }).toUpperCase();
    find('.date-weekday').textContent = format({ weekday: 'long' });
    find('h3').textContent = event.title;
    find('.event-time').textContent = event.time;
    find('.event-location strong').textContent = event.venue;
    find('.event-location p').textContent = event.address;
    find('.map-link').href = safeUrl(event.mapUrl);
    find('.calendar-button').id = isAkad ? 'akad-calendar' : 'calendar-button';
    find('.calendar-button').addEventListener('click', () => saveEvent(event, isAkad));
    find('.small-label').textContent = isAkad ? 'MENUJU HARI AKAD' : 'MENUJU HARI BAHAGIA';
    const counter = find('.countdown');
    const units = ['Hari', 'Jam', 'Menit', 'Detik'];
    const digits = units.map((unit, index) => {
      if (index) counter.append(make('i', '', ':'));
      const cell = make('div'),
        number = make('b');
      cell.append(number, make('span', '', unit));
      counter.append(cell);
      return number;
    });
    const end = event.endDate
      ? Date.parse(event.endDate)
      : Date.parse(event.date.slice(0, 10) + 'T00:00:00+08:00') + 86400000;
    function tick() {
      const now = Date.now();
      let seconds = Math.max(0, (date.getTime() - now) / 1000);
      digits.forEach((digit, index) => {
        const divisor = [86400, 3600, 60, 1][index];
        const value = Math.floor(seconds / divisor);
        digit.textContent = String(value).padStart(2, '0');
        seconds %= divisor;
      });
      if (now >= date.getTime())
        find('.countdown-label').textContent =
          now >= end ? 'Terima kasih atas doa dan cinta Anda.' : 'Hari bahagia kami telah tiba!';
    }
    tick();
    setInterval(tick, 1000);
  }
  // Share the schedule between the invitation, email and WhatsApp.
  const takalar = c.akad && {
    ...c.akad,
    location: 'Takalar',
    time:
      new Date(c.akad.date).toLocaleTimeString('id-ID', {
        timeZone: c.timeZone,
        hour: '2-digit',
        minute: '2-digit',
        hourCycle: 'h23',
      }) +
      ' ' +
      c.timeZoneLabel +
      ' – selesai',
  };
  const unhas = { ...c.events[0], location: 'UNHAS', date: c.date, endDate: c.endDate };
  if (takalar) renderEvent($('#akad'), takalar, true);
  renderEvent($('#acara'), unhas, false);
  const lightbox = $('#lightbox');
  if (lightbox) initGallery();
  function initGallery() {
    $('#gallery-note').textContent = c.photosAreSamples
      ? 'Foto inspirasi · akan diganti dengan foto kami.'
      : 'Kenangan yang akan selalu kami simpan.';
    let galleryIndex = 0;
    $('.invitation-nav a[href="#galeri"]').hidden = !c.gallery.length;
    $('#galeri').hidden = !c.gallery.length;
    c.gallery.forEach((photo, index) => {
      const button = make('button', 'gallery-item');
      if (photo.wide) button.classList.add('gallery-wide');
      if (photo.compact) button.classList.add('gallery-compact');
      button.type = 'button';
      button.setAttribute('aria-label', 'Perbesar foto ' + (index + 1) + ': ' + photo.alt);
      const img = make('img');
      img.src = safeUrl(photo.src);
      img.alt = photo.alt;
      img.loading = 'lazy';
      imageFallback(img);
      button.append(img);
      button.addEventListener('click', () => openPhoto(index));
      $('#gallery').append(button);
    });

    function openPhoto(index) {
      galleryIndex = (index + c.gallery.length) % c.gallery.length;
      const photo = c.gallery[galleryIndex];
      $('#lightbox-image').src = safeUrl(photo.src);
      $('#lightbox-image').alt = photo.alt;
      if (!lightbox.open) {
        lightbox.showModal();
        document.body.style.overflow = 'hidden';
      }
    }
    $('.lightbox-close').addEventListener('click', () => lightbox.close());
    $('.lightbox-prev').addEventListener('click', () => openPhoto(galleryIndex - 1));
    $('.lightbox-next').addEventListener('click', () => openPhoto(galleryIndex + 1));
    lightbox.addEventListener('close', () => {
      document.body.style.overflow = '';
    });
    lightbox.addEventListener('click', (e) => {
      if (e.target === lightbox) lightbox.close();
    });
    lightbox.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') openPhoto(galleryIndex - 1);
      if (e.key === 'ArrowRight') openPhoto(galleryIndex + 1);
    });
  }

  c.bankAccounts?.forEach((account, index) => {
    const card = make('article', 'bank-card reveal');
    const logo = account.logo
      ? make('img', 'bank-logo')
      : make('span', 'bank-logo bank-name', account.name);
    if (account.logo) {
      logo.src = safeUrl(account.logo);
      logo.alt = account.name;
      logo.width = 120;
      logo.height = 35;
    }
    const number = make('strong', 'bank-number', account.number);
    const holder = make('p', 'bank-holder', `Atas nama ${account.holder}`);
    const button = make('button', 'button outline', 'Salin rekening');
    button.type = 'button';
    button.id = `copy-account-${index}`;
    button.setAttribute('aria-label', `Salin rekening ${account.name} ${account.holder}`);
    button.disabled = !/^\d{6,30}$/.test(account.number);
    button.addEventListener('click', async () => {
      try {
        notify(
          (await copy(account.number))
            ? 'Nomor rekening berhasil disalin.'
            : 'Silakan salin nomor rekening secara manual.',
        );
      } catch {
        notify('Silakan salin nomor rekening secara manual.');
      }
    });
    card.append(logo, number, holder, button);
    $('#gift-accounts').append(card);
  });
  if ($('#bank-warning')) {
    $('#bank-warning').hidden = c.bankAccounts.every((account) => /^\d{6,30}$/.test(account.number));
  }
  if (c.music) {
    const audio = new Audio();
    audio.preload = 'none';
    audio.src = safeUrl(c.music);
    audio.loop = true;
    const button = $('#music-toggle');
    button.hidden = false;
    function updateMusicButton() {
      button.setAttribute('aria-pressed', String(!audio.paused));
      button.setAttribute('aria-label', audio.paused ? 'Putar musik' : 'Jeda musik');
      button.textContent = audio.paused ? '♫' : 'Ⅱ';
    }
    async function playMusic() {
      try {
        await audio.play();
      } catch (error) {
        updateMusicButton();
        if (error.name !== 'AbortError') notify('Ketuk tombol musik untuk mencoba lagi.');
      }
    }
    audio.addEventListener('play', updateMusicButton);
    audio.addEventListener('pause', updateMusicButton);
    $('#open-invitation').addEventListener('click', playMusic, { once: true });
    button.addEventListener('click', () => (audio.paused ? playMusic() : audio.pause()));
  }
  setText('#contact-phone', c.contact.phone);
  setText('#gift-contact-phone', c.contact.phone);
  $('#copy-gift-phone')?.addEventListener('click', async () => {
    try {
      notify(
        (await copy(c.contact.phone))
          ? 'Nomor WhatsApp berhasil disalin.'
          : 'Silakan salin nomor WhatsApp secara manual.',
      );
    } catch {
      notify('Silakan salin nomor WhatsApp secara manual.');
    }
  });
  $('#copy-phone').addEventListener('click', async () => {
    try {
      notify(
        (await copy(c.contact.phone))
          ? 'Nomor telepon berhasil disalin.'
          : 'Silakan salin nomor telepon secara manual.',
      );
    } catch {
      notify('Silakan salin nomor telepon secara manual.');
    }
  });
  initAttendance();

  function initAttendance() {
    const attendanceName = $('#attendance-name'),
      attendanceParty = $('#attendance-party');
    const attendanceEvent = $('#attendance-event');

    const attendanceChoices = { unhas: [unhas] };
    if (takalar) {
      attendanceChoices.takalar = [takalar];
      attendanceChoices.both = [takalar, unhas];
    } else {
      // The reception is the only option, so no placeholder or extra selection is needed.
      attendanceEvent.replaceChildren();
    }
    for (const item of [takalar, unhas].filter(Boolean)) {
      const date = new Date(item.date).toLocaleDateString('id-ID', {
        timeZone: c.timeZone,
        day: 'numeric',
        month: 'long',
        year: 'numeric',
      });
      attendanceEvent.add(new Option(item.location + ' · ' + date, item.location.toLowerCase()));
    }
    if (takalar) attendanceEvent.add(new Option('Keduanya · Takalar & UNHAS', 'both'));
    const attendanceButton = $('#attend-button'),
      attendanceStatus = $('#attendance-status');
    let partyLimit = 10,
      sendingAttendance = false;
    function setPartyLimit(limit) {
      attendanceParty.replaceChildren();
      partyLimit = limit;
      for (let count = 1; count <= limit; count++) {
        const option = make('option', '', `${count} orang`);
        option.value = count;
        attendanceParty.append(option);
      }
    }
    setPartyLimit(10);
    function receiptKey() {
      return `km-attendance:${c.date}:${token || attendanceName.value.trim().toLocaleLowerCase('id-ID')}`;
    }
    const attendanceWhatsApp = $('#attendance-whatsapp');
    function restoreAttendance(restoreSavedParty = false) {
      if (sendingAttendance) return;
      attendanceWhatsApp.hidden = true;
      let receipt;
      try {
        receipt = JSON.parse(localStorage.getItem(receiptKey()));
      } catch {
        /* Storage is optional. */
      }
      // Confirmations saved before venue selection were for UNHAS only.
      let savedEvent = receipt?.event || 'unhas';
      if (!takalar && savedEvent === 'both') savedEvent = 'unhas';
      if (!attendanceChoices[savedEvent]) receipt = null;
      if (
        restoreSavedParty &&
        receipt?.originalName === attendanceName.value &&
        typeof receipt.name === 'string'
      ) {
        attendanceName.value = receipt.name;
      }
      if (
        restoreSavedParty &&
        receipt &&
        receipt.name === attendanceName.value.trim() &&
        Number.isInteger(receipt.party) &&
        receipt.party >= 1 &&
        receipt.party <= partyLimit
      ) {
        attendanceParty.value = String(receipt.party);
        attendanceEvent.value = savedEvent;
      }
      $('label[for="attendance-party"]').textContent =
        attendanceEvent.value === 'both' ? 'Jumlah yang hadir per acara' : 'Jumlah yang hadir';
      const confirmed =
        receipt &&
        savedEvent === attendanceEvent.value &&
        receipt.name === attendanceName.value.trim() &&
        String(receipt.party) === attendanceParty.value;
      attendanceStatus.textContent = confirmed ? 'Terima kasih! Kehadiran Anda sudah dikonfirmasi.' : '';
      if (confirmed) attendanceStatus.dataset.state = 'success';
      else delete attendanceStatus.dataset.state;
      attendanceButton.textContent = confirmed ? 'Sudah dikonfirmasi' : 'Hadir';
      attendanceButton.disabled = Boolean(confirmed);
    }
    attendanceName.addEventListener('input', () => restoreAttendance());
    attendanceParty.addEventListener('change', () => restoreAttendance());
    attendanceEvent.addEventListener('change', () => restoreAttendance());
    $('#attendance-form').addEventListener('submit', async (event) => {
      event.preventDefault();
      if (sendingAttendance || attendanceButton.disabled) return;
      const name = attendanceName.value.trim();
      const choice = attendanceEvent.value;
      const selected = attendanceChoices[choice];
      if (!selected) return;
      const locations = selected.map((item) => item.location).join(' & ');
      const details = (field) => selected.map((item) => item[field]).join(' / ');
      const dates = selected.map((item) =>
        new Date(item.date).toLocaleDateString('id-ID', {
          timeZone: c.timeZone,
          weekday: 'long',
          day: 'numeric',
          month: 'long',
          year: 'numeric',
        }),
      );
      if (!name) {
        attendanceName.value = '';
        attendanceName.reportValidity();
        return;
      }
      const party = Number(attendanceParty.value);
      if (!Number.isInteger(party) || party < 1 || party > partyLimit) return;
      sendingAttendance = true;
      attendanceWhatsApp.hidden = true;
      let needsActivation = false;
      attendanceButton.disabled = true;
      attendanceButton.textContent = 'Mengirim…';
      attendanceName.readOnly = true;
      attendanceParty.disabled = attendanceEvent.disabled = true;
      $('#attendance-form').setAttribute('aria-busy', 'true');
      attendanceStatus.textContent = 'Sedang mengirim konfirmasi kehadiran Anda…';
      delete attendanceStatus.dataset.state;
      try {
        const endpoint =
          window.WEDDING_PREVIEW_ATTENDANCE_ENDPOINT ||
          `https://formsubmit.co/ajax/${encodeURIComponent(c.attendance.email)}`;
        const response = await fetch(endpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          // FormSubmit requires an HTTP referrer. Override the page's no-referrer
          // policy for this request, keeping personal guest tokens out of the URL.
          referrer: location.origin + location.pathname,
          referrerPolicy: 'no-referrer-when-downgrade',
          signal: AbortSignal.timeout(20000),
          body: JSON.stringify({
            name,
            Kehadiran: 'Hadir',
            Jumlah_tamu: party,
            Acara: selected.map((item) => item.location + ' - ' + item.title).join(' / '),
            Tanggal: dates.join(' / '),
            Waktu: details('time'),
            Tempat: details('venue'),
            Alamat: details('address'),
            Waktu_konfirmasi: new Date().toISOString(),
            _subject: `Hadir ${locations} — ${name} — Pernikahan ${c.couple.groomShort} & ${c.couple.brideShort}`,
            _template: 'table',
            _captcha: 'false',
            _url: c.attendance.formUrl || location.origin + location.pathname,
          }),
        });
        const result = await response.json();
        needsActivation = /activat|verif|confirm your email/i.test(result.message || '');
        if (!response.ok || ![true, 'true'].includes(result.success) || needsActivation) {
          throw new Error('Confirmation not accepted');
        }
        // Save only after acceptance. A reload cannot accidentally send the same RSVP again.
        try {
          localStorage.setItem(
            receiptKey(),
            JSON.stringify({
              name,
              party,
              event: choice,
              originalName: token ? $('#guest-name').textContent : undefined,
            }),
          );
        } catch {
          /* Sending works without local storage. */
        }
        attendanceStatus.textContent = 'Terima kasih! Kehadiran Anda sudah dikonfirmasi.';
        attendanceStatus.dataset.state = 'success';
        attendanceButton.textContent = 'Sudah dikonfirmasi';
      } catch {
        attendanceButton.disabled = false;
        attendanceButton.textContent = 'Hadir';
        attendanceStatus.dataset.state = 'error';
        attendanceStatus.textContent = needsActivation
          ? 'Formulir belum aktif. Silakan konfirmasi lewat WhatsApp dan tekan Kirim di aplikasi.'
          : 'Pengiriman belum terkonfirmasi. Coba lagi atau kirim pesan lewat WhatsApp.';
        const phone = c.contact.phone.replace(/\D/g, '').replace(/^0/, '62');
        const schedule = selected.map((item, i) => item.location + ' (' + dates[i] + ')').join(' dan ');
        const message = `Assalamu’alaikum, saya ${name} mengonfirmasi kehadiran untuk pernikahan ${c.couple.groomShort} & ${c.couple.brideShort} di ${schedule}. Jumlah yang hadir: ${party} orang${choice === 'both' ? ' per acara' : ''}.`;
        attendanceWhatsApp.href = 'https://wa.me/' + phone + '?text=' + encodeURIComponent(message);
        attendanceWhatsApp.hidden = false;
      } finally {
        sendingAttendance = false;
        attendanceName.readOnly = false;
        attendanceParty.disabled = attendanceEvent.disabled = false;
        $('#attendance-form').removeAttribute('aria-busy');
      }
    });
    async function loadGuest() {
      if (!token) return;
      attendanceName.readOnly = true;
      attendanceName.autocomplete = 'off';
      attendanceButton.disabled = attendanceEvent.disabled = attendanceParty.disabled = true;
      try {
        if (!validToken) throw new Error('Invalid token');
        const response = await fetch(new URL(`invitations/${token}.json`, siteRoot), {
          signal: AbortSignal.timeout(10000),
        });
        if (!response.ok) throw new Error('Not found');
        const guest = await response.json();
        if (!guest || typeof guest.name !== 'string' || !guest.name.trim())
          throw new Error('Invalid invitation');
        const guestName = guest.name.trim();
        attendanceName.readOnly = false;
        attendanceName.value = guestName;
        attendanceEvent.disabled = attendanceParty.disabled = false;
        setPartyLimit(Math.min(10, Math.max(1, Math.floor(Number(guest.max_party) || 1))));
        restoreAttendance(true);
        $('#guest-name').textContent = guestName;
        $('#guest-note').textContent = 'Undangan ini kami persembahkan khusus untuk Anda.';
      } catch {
        attendanceStatus.textContent =
          'Nama tamu tidak dapat dimuat. Muat ulang atau hubungi mempelai untuk memeriksa tautan.';
        attendanceStatus.dataset.state = 'error';
        $('#guest-name').textContent = 'Tautan undangan tidak ditemukan';
        $('#guest-note').textContent = 'Mohon hubungi mempelai untuk mendapatkan tautan yang benar.';
      }
    }
    loadGuest();
  }

  // Keep source artwork intact: each image reveals one quarter of the same frame.
  const scenes = [...$$('.scene')].filter((scene) => !scene.hidden);
  scenes.forEach((scene) => {
    const frame = make('div', 'scene-frame');
    frame.setAttribute('aria-hidden', 'true');
    for (const corner of ['tl', 'tr', 'bl', 'br']) {
      const img = make('img', `frame-piece frame-${corner}`);
      img.src = safeUrl(c.frameImage);
      img.alt = '';
      img.decoding = 'async';
      frame.append(img);
    }
    scene.prepend(frame);
    scene.querySelectorAll('.reveal').forEach((el, index) => {
      el.style.setProperty('--delay', `${Math.min(0.22 + index * 0.09, 0.85)}s`);
    });
  });
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const navLinks = [...$$('.invitation-nav a')];
  const visibleScenes = new Set();
  let activeScene;
  function updateNavigation() {
    if (!visibleScenes.size) return;
    const focusY = innerHeight * 0.4;
    activeScene = [...visibleScenes].reduce((closest, scene) => {
      const bounds = scene.getBoundingClientRect();
      const distance = focusY < bounds.top ? bounds.top - focusY : Math.max(0, focusY - bounds.bottom);
      return !closest || distance < closest.distance ? { scene, distance } : closest;
    }, null).scene;
    // The prayer and closing pages share the nearest relevant navigation item.
    const id =
      activeScene.id === 'doa' ? 'keluarga' : activeScene.id === 'penutup' ? 'ucapan' : activeScene.id;
    navLinks.forEach((link) => {
      const active = link.hash === `#${id}`;
      link.classList.toggle('active', active);
      if (active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
      if (active) {
        const nav = link.parentElement;
        if (
          link.offsetLeft < nav.scrollLeft ||
          link.offsetLeft + link.offsetWidth > nav.scrollLeft + nav.clientWidth
        ) {
          nav.scrollTo({
            left: Math.max(0, link.offsetLeft - (nav.clientWidth - link.offsetWidth) / 2),
            behavior: 'auto',
          });
        }
      }
    });
  }
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('in-view');
            visibleScenes.add(entry.target);
          } else {
            visibleScenes.delete(entry.target);
            // Re-arm only after a section has fully left the viewport.
            entry.target.classList.remove('in-view');
          }
        });
        updateNavigation();
      },
      { threshold: 0, rootMargin: '-8% 0px -8% 0px' },
    );
    scenes.forEach((scene) => observer.observe(scene));
    if (!reducedMotion.matches) document.documentElement.classList.add('motion-ready');
    let scrollPending = false;
    addEventListener(
      'scroll',
      () => {
        if (!scrollPending) {
          scrollPending = true;
          requestAnimationFrame(() => {
            updateNavigation();
            scrollPending = false;
          });
        }
      },
      { passive: true },
    );
  }
  reducedMotion.addEventListener('change', (event) => {
    document.documentElement.classList.toggle(
      'motion-ready',
      !event.matches && 'IntersectionObserver' in window,
    );
  });

  // CSS handles snapping. Help short wheel/swipe gestures cross a page boundary,
  // while allowing normal reading within sections taller than the screen.
  function pageAtTop() {
    return scenes.find((scene) => {
      const rect = scene.getBoundingClientRect();
      return rect.top <= 2 && rect.bottom > 2;
    });
  }
  function adjacentPage(scene, direction) {
    if (!scene) return;
    const rect = scene.getBoundingClientRect();
    const atEdge = direction > 0 ? rect.bottom <= innerHeight + 2 : rect.top >= -2;
    return atEdge ? scenes[scenes.indexOf(scene) + direction] : null;
  }
  function turnPage(scene) {
    scene.scrollIntoView({ behavior: reducedMotion.matches ? 'instant' : 'smooth', block: 'start' });
  }
  let wheelIntent = 0,
    lastWheelTime = 0,
    turningUntil = 0;
  addEventListener(
    'wheel',
    (event) => {
      if (
        document.documentElement.dataset.invitation !== 'open' ||
        event.ctrlKey ||
        lightbox?.open ||
        Math.abs(event.deltaX) > Math.abs(event.deltaY) ||
        !event.deltaY ||
        event.target.closest('input, textarea, select, [contenteditable="true"]')
      )
        return;
      const now = performance.now();
      if (now < turningUntil) {
        event.preventDefault();
        turningUntil = Math.max(turningUntil, now + 160);
        return;
      }
      const direction = Math.sign(event.deltaY);
      const next = adjacentPage(pageAtTop(), direction);
      if (!next) {
        wheelIntent = 0;
        return;
      }
      event.preventDefault();
      if (now - lastWheelTime > 180 || Math.sign(wheelIntent) !== direction) wheelIntent = 0;
      lastWheelTime = now;
      const pixels =
        event.deltaY * (event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? innerHeight : 1);
      wheelIntent += pixels;
      if (Math.abs(wheelIntent) >= 24) {
        wheelIntent = 0;
        turningUntil = now + (reducedMotion.matches ? 250 : 900);
        turnPage(next);
      }
    },
    { passive: false },
  );
  let swipe;
  addEventListener(
    'touchstart',
    (event) => {
      swipe = null;
      if (
        document.documentElement.dataset.invitation !== 'open' ||
        event.touches.length !== 1 ||
        lightbox?.open ||
        event.target.closest('input, textarea, select, [contenteditable="true"]')
      )
        return;
      const touch = event.touches[0],
        scene = pageAtTop();
      swipe = {
        x: touch.clientX,
        y: touch.clientY,
        next: adjacentPage(scene, 1),
        previous: adjacentPage(scene, -1),
      };
    },
    { passive: true },
  );
  addEventListener(
    'touchmove',
    (event) => {
      if (!swipe || event.touches.length !== 1) return;
      const touch = event.touches[0],
        dy = swipe.y - touch.clientY,
        dx = swipe.x - touch.clientX;
      const next = dy > 0 ? swipe.next : swipe.previous;
      // Stop native fling momentum only for a page-turn gesture at a section edge.
      if (next && event.cancelable && Math.abs(dy) >= 10 && Math.abs(dy) > Math.abs(dx) * 1.2)
        event.preventDefault();
    },
    { passive: false },
  );
  addEventListener(
    'touchend',
    (event) => {
      if (!swipe || event.touches.length || !event.changedTouches.length) {
        swipe = null;
        return;
      }
      const touch = event.changedTouches[0],
        dy = swipe.y - touch.clientY,
        dx = swipe.x - touch.clientX;
      const next = dy > 0 ? swipe.next : swipe.previous;
      if (next && Math.abs(dy) >= 40 && Math.abs(dy) > Math.abs(dx) * 1.2) turnPage(next);
      swipe = null;
    },
    { passive: true },
  );
  addEventListener(
    'touchcancel',
    () => {
      swipe = null;
    },
    { passive: true },
  );

  $('#open-invitation').addEventListener('click', (event) => {
    event.preventDefault();
    document.documentElement.dataset.invitation = 'open';
    $('#open-invitation').setAttribute('aria-expanded', 'true');
    history.replaceState(null, '', '#mempelai');
    $('#couple-title').setAttribute('tabindex', '-1');
    $('#couple-title').focus({ preventScroll: true });
    $('#mempelai').scrollIntoView({
      behavior: reducedMotion.matches ? 'instant' : 'smooth',
      block: 'start',
    });
  });
})();
