# Agency Flow demo

**DEPI — AI Automation by N8N**  
**Target length:** about five minutes

## Before recording

- Open `client-portal/index.html` and confirm [n8n](http://localhost:5678) is running. Keep the portal, n8n, and Telegram ready to switch between.
- Prepare a synthetic bookstore brief, an item waiting for approval, and a previously published example. If live generation takes too long, tell the audience you're switching to a prepared result.
- Use the approved demo mailbox for any lead test. Keep credentials, client data, and the full approval and unsubscribe links off screen.

## Egyptian Arabic script

### 0:00–0:45 — The problem and solution

*Start on the portal home page.*

«تخيّلوا إن عندنا مكتبة صغيرة عايزة تعمل بوست عن كتب الأطفال. صاحب المكتبة يبعت التفاصيل على واتساب، وحد يكتب البوست في ملف، وحد تاني يبعت الصورة على تليجرام. بعد شوية الفريق يسأل: أنهي نسخة اتوافق عليها؟ والصورة دي لنفس البوست؟ والبوست اتنشر ولا لسه؟

دي المشكلة اللي اشتغلنا عليها في **Agency Flow** ضمن مبادرة **DEPI**، تراك **AI Automation by N8N**. جمعنا خطوات الشغل في مكان واحد. العميل يقدّم الطلب من الموقع، وn8n ينظّم الشغل، والـAI يساعد في كتابة المحتوى وتجهيز الصورة. وفي الآخر، حد من فريق الوكالة بيراجع وبيوافق قبل النشر.»

### 0:45–1:35 — The client brief

*Click «بريف جديد» and show the campaign details and key message fields.*

«دي واجهة العميل بالعربي. هنعمل بريف لمكتبة محلية. المطلوب بوست يعرّف الأهالي بقصص الأطفال، والصورة نِظهر فيها كتب أطفال على رفوف المكتبة. الرسالة الأساسية هي: زوروا المكتبة واختاروا قصة تقروها مع أولادكم. التفاصيل دي بتساعد السيستم يكتب عن الموضوع الصح ويجهّز صورة مناسبة. بعد الإرسال، الطلب بيتسجّل برقم نقدر نتابع بيه حالته.»

### 1:35–3:00 — Draft, review, and publication

*Open n8n. Show the writer, QA, and approval workflows. Then show the Telegram preview and the prepared published post.*

«هنا n8n بيشغّل الخطوات بالترتيب. الأول الـAI بيكتب مسودة من البريف. بعدها خطوة مراجعة الجودة بتشيّك على المحتوى وقواعد البراند. ولو مسودة محتاجة تعديل، بترجع تتعدّل بعدد محاولات محدد.

بعد ما المحتوى يعدّي المراجعة، بنجهّز صورة بمقاس **٥١٢ في ٥١٢** باستخدام **Cloudflare Workers AI**. المراجع بيستلم معاينة على تليجرام وبيشوف النص والصورة مع بعض. لو وافق، البوست بيتنشر على قناة تليجرام، ورابطه بيتسجّل في السيستم. ولو رفض، ملاحظاته بتتسجّل عشان الفريق يعرف إيه اللي محتاج يتعدّل.»

### 3:00–4:30 — Leads, status, and reporting

*Return to the portal. Open «تسجيل ليد», then «حالة الطلب». Show a prepared status result and weekly report.*

«البريف هو طلب من عميل عايز محتوى. أما الليد فهو شخص مهتم بخدمات الوكالة. لما نسجّل ليد، السيستم بيبعت له رسالة ترحيب. فيه وورك فلو منفصل بيشيّك على ردود Gmail كل خمس دقايق. لو الليد رد، المتابعات التلقائية بتقف. ولو Gmail مش متاح وقت المتابعة، السيستم بيتخطّى الرسالة دي لأنّه مش قادر يتأكد إذا كان الليد ردّ.

ومن صفحة **حالة الطلب**، العميل يقدر يشوف المسودات والصور ورابط البوست لما يتنشر. والتقرير الأسبوعي بيجمّع أرقام المحتوى والليدز من البيانات اللي اتسجّلت.»

### 4:30–5:00 — Close

«بدأنا بطلب من مكتبة، وشفنا إزاي اتحوّل لمسودة وصورة، وإزاي فريق الوكالة راجعهم قبل النشر. ومن نفس الموقع، العميل يقدر يشوف طلبه وصل لفين. شكرًا.»

If generation is still running, say «هفتح دلوقتي نتيجة من تجربة كنت مجهّزها قبل التسجيل عشان تشوفوا شكلها.»

## OBS recording checklist

- For this demo, use **Settings → Output → Simple → Recording**, select **Software (x264)**, and record in **MKV**. Start at **1080p, 30 FPS**. Use **File → Remux Recordings** if you need MP4. [OBS recording guide](https://obsproject.com/kb/standard-recording-output-guide/)
- If **Display Capture** stays black on OBS 25.0.8 and the computer has integrated graphics and NVIDIA, close OBS and set `obs64.exe` to **Power saving** in **Windows Settings → System → Display → Graphics**. Reopen OBS. For newer versions, try the **Windows** capture method in the Display Capture properties. [OBS GPU selection guide](https://obsproject.com/kb/gpu-selection-guide) · [OBS display capture guide](https://obsproject.com/kb/laptop-troubleshooting)
- Record and play back 10 seconds. Check that the website text is readable, the desktop appears, and your mic is audible.
