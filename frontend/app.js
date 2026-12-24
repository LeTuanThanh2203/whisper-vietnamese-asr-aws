'use strict';

const $ = id => document.getElementById(id);
const paths = {
  wave:'M3 10v4m4-8v12m5-16v20m5-16v12m4-8v4',
  history:'M3 4v6h6M3.5 10a9 9 0 1 1 1.6 7M12 7v5l3 2',
  settings:'M9.5 3 10 1.8h4L15 5l2 .9 3-1 2 3.5-2.4 2.1v3L22 15.6 20 19l-3-1-2 .9-1 3.2h-4l-1-3.2-2-.9-3 1-2-3.4 2.4-2.1v-3L2 8.4 4 5l3 1 2-.9.5-2.1ZM15.5 12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0Z',
  play:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM10 8.5l5.5 3.5-5.5 3.5Z',
  upload:'M6 18A5 5 0 0 1 5 8a7 7 0 0 1 13.5 1A4.6 4.6 0 0 1 19 18M12 21V10m-4 4 4-4 4 4',
  download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  plus:'M5 12h14M12 5v14',x:'M6 6l12 12M18 6 6 18',
  bolt:'M14 2 4 14h7l-1 8L20 10h-7Z',
  layers:'m2 7 10-5 10 5-10 5Zm0 5 10 5 10-5M2 17l10 5 10-5',
  arrow:'M20 12H4m6-6-6 6 6 6',
  search:'M18 10a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0ZM16 16l5 5',
  refresh:'M20 4v6h-6M4 20v-6h6M20 10a8 8 0 0 0-15-2m-1 6a8 8 0 0 0 15 2',
  copy:'M9 9h12v12H9zM15 5V3H3v12h2',
  file:'M14 2H5v20h14V7Zm0 0v5h5M8 14v2m4-5v8m4-5v2'
};
function icon(name) {
  const i = document.createElement('i');
  i.setAttribute('aria-hidden', 'true');
  i.innerHTML = `<svg viewBox="0 0 24 24"><path d="${paths[name]}"/></svg>`;
  return i;
}
document.querySelectorAll('i[data-icon]').forEach(i => i.replaceWith(icon(i.dataset.icon)));

// Layered sound wave, drawn locally so dragging private files never sends them off-site.
function drawWave() {
  let svg = `<defs>
    <linearGradient id="ink"><stop stop-color="#a88bff" stop-opacity="0"/><stop offset=".28" stop-color="#b7adff"/><stop offset=".66" stop-color="#b6fdff"/><stop offset="1" stop-color="#e6cbff"/></linearGradient>
    <linearGradient id="bars" gradientUnits="userSpaceOnUse" x1="0" y1="55" x2="0" y2="245"><stop stop-color="#e9e8ff"/><stop offset=".6" stop-color="#adcaff"/><stop offset="1" stop-color="#aa90ff"/></linearGradient>
  </defs>`;
  for (let i = 0; i < 53; i++) {
    const t = i / 52;
    svg += `<path d="M245 ${205+t*65} C360 ${320-35*t} 437 ${80-166*t} 537 ${159+27*t} S662 ${285-200*t} 758 ${22+54*t}" fill="none" stroke="url(#ink)" stroke-width=".9" opacity="${.17+.32*t}"/>`;
  }
  for (let i = 0; i < 30; i++) {
    const t = i / 29;
    svg += `<path d="M315 193 Q460 ${350-60*t} 566 ${166-32*t} T790 ${136+125*t}" fill="none" stroke="url(#ink)" stroke-width=".8" opacity=".25"/>`;
  }
  const peaks = [4,10,17,9,23,37,19,14,33,52,67,43,24,34,58,81,53,32,18,35,54,34,12,18,23,14,5];
  peaks.forEach((h,i) => {
    svg += `<path d="M${445+i*8.6} ${150-h}v${h*2}" stroke="url(#bars)" stroke-width="4.6" stroke-linecap="round" opacity="${.74+.23*Math.sin(i/9)}"/>`;
  });
  $('art').innerHTML = svg;
}
drawWave();

const memory = {
  read(key, fallback) {
    try { return JSON.parse(localStorage.getItem('whisper.'+key)) ?? fallback; }
    catch { return fallback; }
  },
  write(key,value) {
    try { localStorage.setItem('whisper.'+key,JSON.stringify(value)); }
    catch { notice('Trình duyệt không cho lưu trên máy. Cấu hình chỉ dùng được trong tab này.',true); }
  }
};
let endpoint = memory.read('endpoint','');
let key = memory.read('key','');
let items = [], batch = '', phase = 'draft', worker = '', timer, checking = false;
let selected, format, previewVersion = 0;
const labels = {READY:'Sẵn sàng',UPLOADING:'Đang tải',UPLOADED:'Đã tải lên',PENDING_UPLOAD:'Chờ tải lên',
  QUEUED:'Đang chờ',PROCESSING:'Đang xử lý',COMPLETED:'Hoàn tất',FAILED:'Thất bại'};
const mime = {wav:'audio/wav',mp3:'audio/mpeg',m4a:'audio/mp4',ogg:'audio/ogg',flac:'audio/flac'};
const terminal = row => ['COMPLETED','FAILED'].includes(row.status);
const busy = () => ['upload','watch'].includes(phase);
const chosen = () => document.querySelector('[name=model]:checked').value;
function notice(message = '',problem = false) {
  $('message').textContent = message;
  $('message').classList.toggle('problem',problem);
  $('message').hidden = !message;
}
function page(history) {
  $('home').hidden = history;
  $('history').hidden = !history;
  $('homeTab').removeAttribute('aria-current');
  $('historyTab').removeAttribute('aria-current');
  $(history ? 'historyTab':'homeTab').setAttribute('aria-current','page');
  if (history) renderHistory();
}
$('homeTab').onclick = $('back').onclick = () => page(false);
$('historyTab').onclick = () => page(true);
document.querySelectorAll('[data-close]').forEach(b => b.onclick = () => b.closest('dialog').close());

function showConfig() {
  $('endpoint').value = endpoint;
  $('apiKey').value = key;
  $('remember').checked = Boolean(memory.read('key',''));
  $('configError').textContent = '';
  $('config').showModal();
}
$('configBtn').onclick = showConfig;
$('configForm').onsubmit = event => {
  event.preventDefault();
  let url;
  try { url = new URL($('endpoint').value.trim()); } catch {}
  const value = $('apiKey').value.trim();
  if (!url || url.protocol !== 'https:' || url.username || url.password || url.search || url.hash ||
      !/^[a-z0-9]+\.execute-api\.[a-z0-9-]+\.amazonaws\.com$/.test(url.hostname) ||
      !/^\/[\w-]+\/?$/.test(url.pathname) || url.port) {
    $('configError').textContent = 'Nhập URL HTTPS của API Gateway, gồm tên stage (ví dụ /dev).';
    return;
  }
  if (!value || /\s/.test(value)) {
    $('configError').textContent = 'Kiểm tra khóa API. Khóa không được chứa khoảng trắng.';
    return;
  }
  saveConfig(url.href.replace(/\/$/,''),value);
};
$('forget').onclick = () => saveConfig('','');
function saveConfig(url,value) {
  if (url !== endpoint && batch) reset();
  endpoint = url;
  key = value;
  $('apiKey').value = '';
  $('config').close();
  notice(value ? 'Đã lưu cấu hình. Kết nối sẽ được kiểm tra khi bạn gửi hoặc tra cứu lô.' : 'Đã xóa cấu hình API.');
  memory.write('key',$('remember').checked ? key : '');
  memory.write('endpoint',endpoint);
  render();
  if (!$('history').hidden) renderHistory();
}

const size = n => n < 1048576 ? Math.max(1,Math.round(n/1024))+' KB' : (n/1048576).toFixed(1)+' MB';
function addFiles(list) {
  if (phase !== 'draft' || checking) return;
  const errors = [];
  for (const file of list) {
    const ext = file.name.split('.').pop().toLowerCase();
    let reason = '';
    if (!file.name.includes('.') || !Object.hasOwn(mime,ext)) reason = 'định dạng không hỗ trợ';
    else if (!file.size) reason = 'tệp trống';
    else if (file.size > 50*1024*1024) reason = 'vượt quá 50 MB';
    else if (items.some(r => r.fileName===file.name && r.file.size===file.size && r.file.lastModified===file.lastModified)) reason = 'đã có trong danh sách';
    if (reason) errors.push(`${file.name} (${reason})`);
    else items.push({file,fileName:file.name,type:file.type||mime[ext],status:'READY'});
  }
  notice(errors.length ? 'Đã bỏ qua '+errors.join(', ') : '',true);
  render();
}
$('pick').onclick = () => $('files').click();
$('files').onchange = event => { addFiles(event.target.files); event.target.value = ''; };
for (const name of ['dragover','drop']) {
  window.addEventListener(name,e => e.preventDefault());
}
$('drop').ondragover = () => $('drop').classList.toggle('drag',phase==='draft');
$('drop').ondragleave = e => { if (!$('drop').contains(e.relatedTarget)) $('drop').classList.remove('drag'); };
$('drop').ondrop = e => { $('drop').classList.remove('drag'); addFiles(e.dataTransfer.files); };
document.querySelectorAll('[name=model]').forEach(radio => radio.onchange = render);
function reset() {
  clearTimeout(timer);
  batch = worker = '';
  phase = 'draft';
  items = [];
  notice();
  render();
}
$('reset').onclick = $('clear').onclick = reset;

function button(label,action,style='link') {
  const b = document.createElement('button');
  b.textContent = label;
  b.className = style;
  b.onclick = action;
  return b;
}
function el(tag,content,style='') {
  const node = document.createElement(tag);
  node.className = style;
  if (content != null) node.textContent = content;
  return node;
}
function render() {
  const draft = phase==='draft', hasFiles = items.length>0;
  $('indicator').classList.toggle('ready',!!key);
  $('configText').textContent = key ? 'Đã cấu hình' : 'Cấu hình API';
  $('configBtn').disabled = busy() || checking;
  $('pick').disabled = !draft || checking;
  $('count').textContent = items.length;
  $('empty').hidden = hasFiles;
  $('tableBox').hidden = !hasFiles;
  $('refresh').hidden = !batch || phase==='upload';
  $('refresh').disabled = checking;
  $('clear').hidden = !hasFiles || !draft;
  $('reset').hidden = draft || busy() || checking;
  $('sample').hidden = hasFiles || !draft;
  $('start').disabled = !hasFiles || !draft;
  $('start').querySelector('span').textContent =
    ({upload:'Đang tải tệp…',watch:'Đang phiên âm…',done:'Đã xử lý xong',paused:'Đã tạm dừng',sample:'Kết quả mẫu'})[phase] || 'Bắt đầu phiên âm';
  document.querySelectorAll('[name=model]').forEach(radio => {
    radio.disabled = !draft;
    if (!draft && items[0]?.modelSize) radio.checked = items[0].modelSize === radio.value;
  });
  $('progressBox').hidden = draft || phase==='sample';
  const done = items.filter(terminal).length;
  const failed = items.filter(r => r.status==='FAILED').length;
  const sent = items.filter(r => r.status==='UPLOADED').length;
  const info = phase==='upload' ? `Đã tải ${sent}/${items.length} tệp` :
    `${done-failed}/${items.length} hoàn tất` + (failed ? ` · ${failed} lỗi` : '');
  const state = ({starting_from_stopped:'Đang bật EC2',pending:'EC2 đang khởi động',running:'EC2 đang chạy'})[worker];
  $('progressText').textContent = [info,batch,state].filter(Boolean).join('   ·   ');
  $('progress').max = items.length || 1;
  $('progress').value = phase==='upload' ? sent : done;
  const rows = document.createDocumentFragment();
  items.forEach((row,index) => {
    const tr = el('tr');
    const cell = (value,label) => {
      const td = tr.insertCell();
      if (value instanceof Node) td.append(value); else td.textContent = value;
      if (label) td.dataset.label = label;
      return td;
    };
    const file = el('div',null,'file'), name = el('div',row.fileName);
    const bytes = row.file?.size || row.fileSizeBytes;
    if (bytes) name.append(el('small',size(bytes)));
    file.append(icon('file'),name);
    cell(file);
    cell(row.modelSize || chosen());
    const tag = el('span',labels[row.status] || row.status,'tag '+row.status);
    tag.title = row.status;
    const status = cell(tag);
    if (row.errorMessage) status.append(el('small',row.errorMessage,'fileErr'));
    cell(row.durationSec == null ? '—' : Number(row.durationSec).toFixed(2)+' s','Độ dài');
    cell(row.processingTimeMs == null ? '—' : (row.processingTimeMs/1000).toFixed(2)+' s','Xử lý');
    cell(row.rtf == null ? '—' : Number(row.rtf).toFixed(3),'RTF');
    const action = cell('');
    if (draft) {
      const remove = button('',() => {items.splice(index,1);notice();render();},'icon');
      remove.setAttribute('aria-label','Xóa '+row.fileName);
      remove.append(icon('x'));
      action.append(remove);
    } else if (row.status==='COMPLETED') {
      action.append(button('Xem kết quả',() => read(row)));
    } else if (row.file && row.status==='FAILED' && !busy() && !checking) {
      action.append(button('Thử lại',() => {
        const retry = items.filter(r => r.status==='FAILED' && r.file).map(r=>r.file);
        reset(); addFiles(retry);
      }));
    }
    rows.append(tr);
  });
  $('rows').replaceChildren(rows);
}
/* API Gateway receives the key. S3 receives only the exact signed media type. */
const delay = ms => new Promise(resolve => setTimeout(resolve,ms));
async function request(url,options={},retries=3) {
  for (let attempt=0; ; attempt++) {
    let response;
    try {
      response = await fetch(url,{...options,credentials:'omit',referrerPolicy:'no-referrer',
        signal:AbortSignal.timeout(options.method==='PUT' ? 180000 : 35000)});
    } catch (error) {
      if (attempt < retries && options.method !== 'POST') {
        await delay(1000 * 2**attempt + Math.random()*350);
        continue;
      }
      throw new Error(error.name==='TimeoutError' ? 'Hết thời gian chờ.' : 'Không thể kết nối. Kiểm tra mạng, địa chỉ API và CORS.');
    }
    if (response.ok) return response;
    if (attempt < retries && (response.status===429 || response.status>=500)) {
      await delay(1000 * 2**attempt + Math.random()*350);
      continue;
    }
    const reason = ({
      403: options.method==='PUT' ? 'Liên kết tải lên hết hạn hoặc sai Content-Type.' : 'Kiểm tra API Key, stage hoặc hạn của liên kết.',
      409:'Có tệp đã được gửi. Hãy cập nhật trạng thái trước khi thử lại.',
      413:'Tệp vượt giới hạn 50 MB.',429:'Quá nhiều yêu cầu. Thử lại sau.'
    })[response.status];
    throw new Error(`HTTP ${response.status}. ${reason || 'Không hoàn thành được yêu cầu.'}`);
  }
}
async function api(path,body) {
  const headers = {'x-api-key':key};
  const options = {headers,redirect:'error'};
  if (body) {
    headers['Content-Type']='application/json';
    options.method='POST';
    options.body=JSON.stringify(body);
  }
  // /batch may already have queued a subset when it fails. Never blindly repeat it.
  const response = await request(endpoint+'/jobs'+path,options,path==='/batch'?0:3);
  return response.json();
}
async function upload(row) {
  row.status='UPLOADING';
  render();
  try {
    const signed = await api('/presign',{fileName:row.fileName,contentType:row.type,
      fileSize:row.file.size,batchId:batch});
    if (signed.batchId!==batch || !signed.jobId || !signed.s3Key || !signed.uploadUrl?.startsWith('https://')) {
      throw new Error('Thiếu thông tin tải tệp lên S3.');
    }
    row.jobId=signed.jobId;
    row.s3Key=signed.s3Key;
    await request(signed.uploadUrl,{method:'PUT',headers:{'Content-Type':signed.requiredHeaders?.['Content-Type']||row.type},body:row.file});
    row.status='UPLOADED';
  } catch (error) {
    row.status='FAILED';
    row.uploadFailed=true;
    row.errorMessage=error.message;
  }
  render();
}
$('start').onclick = async () => {
  if (phase!=='draft' || !items.length) return;
  if (!endpoint || !key) return showConfig();
  const modelSize = chosen();
  phase='upload';
  batch='web-'+crypto.randomUUID();
  notice();
  items.forEach(r => r.modelSize=modelSize);
  const queue = items.slice();
  await Promise.all(Array.from({length:Math.min(4,items.length)},async () => {
    while (queue.length) await upload(queue.shift());
  }));
  const ready = items.filter(r => r.status==='UPLOADED');
  if (!ready.length) {
    phase='done';
    batch='';
    notice('Không có tệp nào được gửi đi. Kiểm tra lỗi từng tệp và thử lại.',true);
    return render();
  }
  const jobs=ready.map(({jobId,s3Key,fileName})=>({jobId,s3Key,fileName}));
  const entry = {id:batch,model:modelSize,when:Date.now(),endpoint,ids:jobs.map(j=>j.jobId)};
  memory.write('history',[entry,...memory.read('history',[])].slice(0,30));
  try {
    const result = await api('/batch',{batchId:batch,modelSize,scenario:'adhoc',jobs});
    worker = result.workerState;
    ready.forEach(r => r.status='QUEUED');
    phase='watch';
    if (ready.length!==items.length) notice('Đã gửi các tệp tải lên thành công. Các tệp lỗi có thể thử lại sau.',true);
    await poll();
  } catch(error) {
    phase='paused';
    notice(error.message+' Hãy bấm Cập nhật để kiểm tra lô đã gửi.',true);
    render();
  }
};
const getBatch = id => api('?batchId='+encodeURIComponent(id));
async function poll() {
  if (checking || !batch) return;
  clearTimeout(timer);
  checking = true;
  render();
  try {
    const result = await getBatch(batch);
    worker = result.workerState;
    const jobs = new Map(result.jobs.map(job => [job.jobId,job]));
    for (const row of items) {
      const remote=jobs.get(row.jobId);
      if (remote && !row.uploadFailed && (remote.status!=='PENDING_UPLOAD'||row.status==='UPLOADED')) {
        Object.assign(row,remote);
      }
    }
    if (phase==='paused') notice();
    if (items.every(terminal)) phase='done';
    else if (items.some(r=>['PENDING_UPLOAD','UPLOADED'].includes(r.status))) {
      phase='paused';
      notice('Một số tệp chưa vào hàng đợi. Cập nhật để kiểm tra lại hoặc tạo lô mới cho các tệp này.',true);
    } else phase='watch';
  } catch(error) {
    phase='paused';
    notice(error.message+' Bấm Cập nhật để tiếp tục theo dõi.',true);
  } finally {
    checking=false;
    render();
    if (phase==='watch') timer=setTimeout(poll,4000);
  }
}
$('refresh').onclick = poll;
function renderHistory() {
  const history=memory.read('history',[]).filter(r=>r.endpoint===endpoint);
  const list=$('historyList');
  list.replaceChildren();
  if (!history.length) list.append(el('p','Chưa có lô nào được lưu cho API này.'));
  for (const entry of history) {
    const line = el('div',null,'pastRow'), title = el('div',entry.id);
    title.append(el('small',`${new Date(entry.when).toLocaleString('vi-VN')} · ${entry.model} · ${entry.ids.length} tệp`));
    const forget = button('Bỏ lưu',() => {
      memory.write('history',memory.read('history',[]).filter(r=>r.id!==entry.id || r.endpoint!==entry.endpoint));
      renderHistory();
    },'quiet');
    line.append(title,forget,button('Xem lô',()=>restore(entry.id,entry.ids)));
    list.append(line);
  }
}
$('lookup').onsubmit = e => { e.preventDefault(); restore($('batchId').value.trim()); };
async function restore(id,ids) {
  if (!key || !endpoint) return showConfig();
  if (!id) return;
  page(false);
  if (busy() || checking || (phase==='draft' && items.length)) {
    return notice('Hãy hoàn tất lô hiện tại hoặc xóa danh sách tệp trước khi mở lô khác.',true);
  }
  checking=true;
  notice('Đang tìm lô…');
  render();
  try {
    const result=await getBatch(id);
    const records=result.jobs.filter(r=>!ids || ids.includes(r.jobId));
    if (!records.length) throw new Error('Chưa tìm thấy lô này. Kiểm tra mã lô và cấu hình API.');
    if (ids && records.length!==ids.length) throw new Error('Dữ liệu đang đồng bộ. Tra cứu lại sau ít giây.');
    batch=id; items=records; worker=result.workerState;
    notice();
    phase=items.every(terminal)?'done':'watch';
    if (items.some(r=>r.status==='PENDING_UPLOAD')) {
      phase='paused';
      notice('Lô còn tệp chưa gửi xử lý. Bấm Cập nhật để kiểm tra lại.',true);
    }
    if (phase==='watch') timer=setTimeout(poll,4000);
  } catch (error) { notice(error.message,true); }
  finally { checking=false; render(); }
}

// Excerpts of docs/evidence/week2/ec2/results.jsonl, not a simulated AWS run.
$('sample').onclick = () => {
  if (phase!=='draft' || items.length || checking) return;
  phase='sample';
  notice('Dữ liệu mẫu từ EC2 tuần 2 · Whisper Base · Chỉ có văn bản. Không gửi yêu cầu lên AWS.');
  items=[
    ['03.wav',10.02,3328,0.33218,'Nó cũng tấn công mọi thứ trong nước, nay cả khủng lòng khổng lồ như Tibet cũng không phải là đối thủ với nó.'],
    ['04.wav',11.16,3307,0.29635,'So người có mặt quá lớn nên việc mọi người tới được nơi tổ chức lễ tan tại Quảng Trường Thánh Bitter là không thể.'],
    ['05.wav',14.88,4234,0.28451,'Châu là lục địa tương đó nhỏ, nhưng có nhiều quốc gia độc lập. Thông thường, việc đi qua nhiều quốc gia đồng nghĩa với việc phải sinh, thị thức, và sách, họ chứ nhiều lần.']
  ].map(([fileName,durationSec,processingTimeMs,rtf,txt]) =>
    ({fileName,durationSec,processingTimeMs,rtf,txt,status:'COMPLETED',modelSize:'base'}));
  render();
  $('listTitle').scrollIntoView({block:'nearest'});
};

function read(row) {
  selected=row;
  $('readTitle').textContent=row.fileName;
  $('readInfo').textContent=`Whisper ${row.modelSize} · ${row.durationSec} s`+(phase==='sample'?' · Mẫu tuần 2':'');
  $('srtTab').hidden=phase==='sample';
  $('reader').showModal();
  preview('txt');
}
async function preview(kind) {
  const token=++previewVersion, row=selected;
  format=kind;
  $('txtTab').setAttribute('aria-pressed',kind==='txt');
  $('srtTab').setAttribute('aria-pressed',kind==='srt');
  $('download').replaceChildren(icon('download'),'Tải '+kind.toUpperCase());
  $('copy').replaceChildren(icon('copy'),'Sao chép');
  $('transcript').textContent='Đang tải nội dung…';
  $('find').value=$('hits').textContent='';
  $('download').disabled=$('copy').disabled=$('find').disabled=true;
  try {
    if (typeof row[kind]!=='string') {
      const fetchText = async () => {
        const url=row[kind+'Url'];
        if (!url?.startsWith('https://')) throw new Error('Thiếu liên kết kết quả.');
        return (await request(url,{},1)).text();
      };
      try { row[kind]=await fetchText(); }
      catch {
        // Presigned links expire after 15 minutes.
        const fresh=await getBatch(row.batchId || batch);
        Object.assign(row,fresh.jobs.find(r=>r.jobId===row.jobId));
        row[kind]=await fetchText();
      }
    }
    if (token!==previewVersion) return;
    $('download').disabled=false;
    $('copy').disabled=$('find').disabled=!row[kind];
    highlight();
  } catch (error) {
    if (token===previewVersion) $('transcript').textContent=error.message+' Mở lại để thử lại.';
  }
}
function highlight() {
  const content=selected[format], query=$('find').value.trim(), box=$('transcript');
  box.textContent=content || 'Không phát hiện lời nói trong tệp.';
  $('hits').textContent='';
  if (!query) return;
  const pattern=new RegExp(query.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'giu');
  const parts=document.createDocumentFragment();
  let offset=0,count=0;
  for (const match of content.matchAll(pattern)) {
    parts.append(content.slice(offset,match.index),el('mark',match[0]));
    offset=match.index+match[0].length;
    count++;
  }
  parts.append(content.slice(offset));
  box.replaceChildren(parts);
  $('hits').textContent=count+' kết quả';
  box.querySelector('mark')?.scrollIntoView({block:'nearest'});
}
$('find').oninput=highlight;
$('txtTab').onclick=()=>preview('txt');
$('srtTab').onclick=()=>preview('srt');
$('copy').onclick=async () => {
  try {
    await navigator.clipboard.writeText(selected[format]);
    $('copy').textContent='Đã sao chép';
  } catch {
    const range=document.createRange();
    range.selectNodeContents($('transcript'));
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
    $('copy').textContent='Nhấn Ctrl+C';
  }
};
$('download').onclick=() => {
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([selected[format]],{type:'text/plain;charset=utf-8'}));
  a.download=selected.fileName.replace(/\.[^.]+$/,'')+'.'+format;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
};
render();
