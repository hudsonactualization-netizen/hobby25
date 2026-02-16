async function loadContent(){
  const res = await fetch('content.json', { cache: 'no-store' });
  const data = await res.json();

  if(data.brand){
    const r = document.documentElement;
    if(data.brand.accent_color) r.style.setProperty('--accent', data.brand.accent_color);
    if(data.brand.background) r.style.setProperty('--bg', data.brand.background);
    if(data.brand.text) r.style.setProperty('--text', data.brand.text);
  }

  const title = (data.seo && data.seo.title) ? data.seo.title : (data.business_name || 'Business');
  const desc  = (data.seo && data.seo.description) ? data.seo.description : '';
  document.getElementById('seo-title').textContent = title;
  document.getElementById('seo-desc').setAttribute('content', desc);

  setText('business_name', data.business_name);
  setText('tagline', data.tagline);
  setText('about_text', data.about);
  setText('hours_text', data.hours);
  setText('address_text', data.address || '—');

  const list = document.getElementById('services_list');
  list.innerHTML = '';
  (data.services || []).forEach(s => {
    const card = document.createElement('div');
    card.className = 'card';
    const h = document.createElement('h3');
    h.textContent = s.name || 'Service';
    const p = document.createElement('p');
    p.textContent = s.description || '';
    card.appendChild(h); card.appendChild(p);
    list.appendChild(card);
  });

  const wa = normalizeWhatsApp(data.primary_cta?.value || data.contact?.whatsapp_e164 || '');
  const prefill = encodeURIComponent(data.primary_cta?.prefill || 'Hi!');
  const waUrl = wa ? `https://wa.me/${wa.replace('+','') }?text=${prefill}` : '#';

  setLink('cta_top', waUrl); setLink('cta_primary', waUrl); setLink('cta_bottom', waUrl);
  setText('cta_top', data.primary_cta?.label || 'WhatsApp');
  setText('cta_primary', data.primary_cta?.label || 'Chat on WhatsApp');
  setText('cta_bottom', data.primary_cta?.label || 'Chat on WhatsApp');

  setLink('whatsapp_link', waUrl, 'WhatsApp');
  const phone = data.contact?.phone || '';
  setLink('phone_link', phone ? `tel:${phone}` : '#', phone ? `Call ${phone}` : 'Call');
  const email = data.contact?.email || '';
  setLink('email_link', email ? `mailto:${email}` : '#', email ? email : 'Email');

  const map = data.map_link || '';
  if(map){
    document.getElementById('map_row').style.display = 'grid';
    setLink('map_link', map, 'Open Google Maps');
  }

  const social = document.getElementById('social_links');
  social.innerHTML = '';
  const socials = data.social || {};
  addChip(social, 'Facebook', socials.facebook);
  addChip(social, 'Instagram', socials.instagram);
  addChip(social, 'TikTok', socials.tiktok);

  setText('footer_brand', data.business_name);
  const mode = (data.mode || 'client-owned').toLowerCase();
  const policy = (mode === 'growbiz-managed') ? data.policy?.growbiz_managed_note : data.policy?.client_owned_note;
  setText('footer_policy', policy || '');
  document.getElementById('footer_year').textContent = `© ${new Date().getFullYear()}`;
}
function setText(id, value){ const el = document.getElementById(id); if(el) el.textContent = (value ?? '').toString(); }
function setLink(id, href, textOverride){ const el = document.getElementById(id); if(!el) return; el.href = href || '#'; if(textOverride) el.textContent = textOverride; }
function addChip(root, label, url){ if(!url) return; const a=document.createElement('a'); a.className='chip'; a.href=url; a.target='_blank'; a.rel='noopener'; a.textContent=label; root.appendChild(a); }
function normalizeWhatsApp(v){ if(!v) return ''; let s=String(v).trim().replace(/\s+/g,''); if(s.startsWith('0')) s='254'+s.slice(1); if(s.startsWith('254')) s='+'+s; if(!s.startsWith('+')) s='+'+s; return s; }
loadContent().catch(err => { console.error(err); document.getElementById('seo-title').textContent = 'Website'; });
