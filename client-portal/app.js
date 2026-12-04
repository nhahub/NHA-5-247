document.querySelector('#year').textContent = new Date().getFullYear();
const panel = document.querySelector('#chat-panel');
const input = document.querySelector('#chat-input');
const messages = document.querySelector('#chat-messages');

document.querySelectorAll('[data-open-chat]').forEach(button => button.addEventListener('click', () => { panel.hidden = false; input.focus(); }));
document.querySelector('#chat-close').addEventListener('click', () => { panel.hidden = true; });
document.addEventListener('keydown', event => { if (event.key === 'Escape') panel.hidden = true; });

function reply(question) {
  const text = question.toLowerCase();
  if (/سعر|تكلف|بكام|price|cost/.test(text)) return 'التسعير يتحدد حسب نطاق طلبك. اكتب تفاصيل نشاطك والمحتوى المطلوب في البريف.';
  if (/موافق|نشر|publish|approval/.test(text)) return 'كل منشور بيمر بمراجعة، وبعدها بتوصلك وصلة موافقة قبل نشره على قناة التجربة.';
  if (/ليد|عميل محتمل|lead|ايميل|بريد/.test(text)) return 'نموذج الليدز يسجل العملاء المحتملين لنشاطك. مسار المتابعة يقيّمهم ويرسل ترحيباً، ويمكنهم إلغاء الاشتراك.';
  if (/تقرير|report|نتائج|متابع/.test(text)) return 'التقرير الأسبوعي يجمع نشاط المحتوى والليدز والبريد خلال آخر سبعة أيام.';
  if (/ابد|بريف|brief|اشترك|طلب/.test(text)) return 'ابدأ من زر بريف المحتوى. حدد موضوع الحملة، التفاصيل، الجمهور، اللغة والمنصات.';
  if (/خدم|محتوى|بوست|post|service|سوشيال/.test(text)) return 'بنساعدك في كتابة المحتوى ومراجعته قبل النشر، تسجيل الليدز ومتابعتهم، وتجهيز تقرير أسبوعي.';
  return 'اسألني عن المحتوى، البريف، الموافقة، الليدز أو التقارير. تقدر تبدأ البريف من الصفحة.';
}

function send(question) {
  const text = question.trim();
  if (!text) return;
  for (const [content, kind] of [[text, 'visitor'], [reply(text), 'bot']]) {
    const bubble = document.createElement('div');
    bubble.className = `message ${kind}`;
    bubble.textContent = content;
    messages.append(bubble);
  }
  messages.scrollTop = messages.scrollHeight;
}
document.querySelector('#chat-form').addEventListener('submit', event => { event.preventDefault(); send(input.value); input.value = ''; input.focus(); });
document.querySelectorAll('[data-question]').forEach(button => button.addEventListener('click', () => send(button.dataset.question)));
document.querySelector('#report-form').addEventListener('submit', event => { if (!window.confirm('التقرير هيوصل لبريد العميل المسجّل وبريد الوكالة، مع إشعار تيليجرام. كود التجربة يرسل للوكالة فقط. هل تريد المتابعة؟')) event.preventDefault(); });
