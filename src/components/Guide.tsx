import { useRef } from 'react'
import { useDialog } from './Legal'
import type { Lang } from '../lib/types'
import { dirOf } from '../lib/lang'

/**
 * Two in-page pop-ups, in all four languages (the owner asked for everything translated, 2026-12-08; the translations are machine-drafted):
 * study tips (shown once to first-time visitors, after the Terms pop-up) and the rules of the game
 * (from the Rules button at the top of the title screen).
 */

interface Section {
  title: string
  items: string[]
}

const TIPS: { title: string; intro: string; sections: Section[] } = {
  title: 'Turn revision into a game',
  intro: 'Get Grilled works as a study group game. Here is how to use it to revise your course with friends.',
  sections: [
    {
      title: 'Get the questions from your instructor',
      items: [
        'Ask your instructor for the Get Grilled question file for your course. It is one small file you can share by email, WhatsApp or your course page.',
        'On the title screen, press Question files, then Open a file, and choose it. Its topics show up at the top when you set up a game.',
        'When your instructor sends a newer copy of the same file, open it the same way. It replaces the old one.',
        'Instructors: press Question files, then Make a file. You can paste questions straight from a spreadsheet.',
      ],
    },
    {
      title: 'Make it fun (and make it stick)',
      items: [
        'Play in small teams and take turns answering, so everyone gets a go.',
        'After each answer, have someone explain why it is right. Explaining is the best way to remember.',
        'Start a session with the 100 and 200 tiles to warm up. Save the 500s for when the group is in the zone.',
        'Write down the questions your group missed and play them again next time.',
        'Turn the timer off while you are learning a topic, and turn it on to practise for the exam.',
        'Each member writes five questions on a chapter in the Category builder. Writing good questions is revision too.',
        'Keep sessions short: one board, then a break.',
        'Points are just for fun. If the group disagrees about an answer, check your course notes, and tell your instructor about any question that looks wrong.',
      ],
    },
  ],
}

const RULES: Section[] = [
  {
    title: 'The board',
    items: [
      'Pick up to 6 categories and 2 to 4 teams. Each category has five tiles, from 100 (warm-up) to 500 (expert). Harder tiles are worth more.',
      'The host chooses the overall difficulty when setting up: Easy, Balanced, Standard or Hard. The points on the tiles stay the same; only how hard the questions behind them are changes.',
      'A random team picks first, then the turn passes round the teams one at a time.',
      'With Comeback on, the team in last place picks the next tile instead.',
    ],
  },
  {
    title: 'Answering',
    items: [
      'The host reads the question out. Answers do not need to be in the form of a question, and English, Arabic or the language the game is shown in is fine.',
      'Right answer: the team wins the tile’s points.',
      'Wrong answer: if “Take points away” is on, the team loses the tile’s points. Other teams can still try.',
      'If nobody gets it, the host shows the answer and nobody scores.',
      'With a timer on, the clock starts only once the question is on screen.',
    ],
  },
  {
    title: 'Special tiles',
    items: [
      'Each special tile shows its name first. The question comes when the host presses Next.',
      'Golden tile: double points.',
      'Steal: the team that answers right takes the points from another team.',
      'Audience: someone in the audience answers for the team that picked the tile.',
      'Streak bonus: three right answers in a row earn a team 100 extra points.',
    ],
  },
  {
    title: 'After the board',
    items: [
      'Special round: picture round, true or false, case file, translate it or odd one out. 200 points for each right answer. In clue by clue, the fewer clues a team needs, the more points it gets.',
      'Lightning round: 60 seconds of quick questions. 100 points for each right answer, and nothing is taken away.',
      'Final question: every team writes its answer in secret. 500 points for each team that gets it right.',
      'Tournament: several rounds one after another, such as a double-points board. Scores carry over from round to round.',
    ],
  },
  {
    title: 'Winning',
    items: [
      'The team with the most points at the end wins.',
      'If teams are level at the top, the host can play a tie-breaker: one question at a time for the tied teams only, and the first right answer wins 100 points. A wrong answer costs nothing. If the questions run out, the teams share first place.',
      'The host’s ruling is final. The host can fix a score by hand, for example after a ruling is overturned. Every point won and lost is in the game log, so a challenge can be checked at the end of a round.',
    ],
  },
]

const TIPS_AR: typeof TIPS = {
  title: 'حوّل المراجعة إلى لعبة',
  intro: 'تصلح Get Grilled لعبةً لمجموعات المذاكرة. إليك طريقة استخدامها لمراجعة مقررك مع زملائك.',
  sections: [
    {
      title: 'احصل على الأسئلة من أستاذك',
      items: [
        'اطلب من أستاذك ملف أسئلة Get Grilled لمقررك. إنه ملف صغير واحد يمكن مشاركته بالبريد أو واتساب أو صفحة المقرر.',
        'في شاشة البداية اضغط «ملفات الأسئلة» ثم «افتح ملفًا» واختره. تظهر موضوعاته في الأعلى عند إعداد اللعبة.',
        'إذا أرسل أستاذك نسخة أحدث من الملف نفسه فافتحها بالطريقة نفسها، وستحل محل القديمة.',
        'للأساتذة: اضغطوا «ملفات الأسئلة» ثم «أنشئ ملفًا». يمكنكم لصق الأسئلة مباشرة من جدول بيانات.',
      ],
    },
    {
      title: 'اجعلها ممتعة (وراسخة في الذاكرة)',
      items: [
        'العبوا في فرق صغيرة وتناوبوا على الإجابة ليشارك الجميع.',
        'بعد كل إجابة ليشرح أحدكم سبب صحتها؛ فالشرح أفضل طريقة للتذكّر.',
        'ابدؤوا الجلسة بمربعات 100 و200 للإحماء، واتركوا مربعات 500 لحين تكون المجموعة في أوج تركيزها.',
        'دوّنوا الأسئلة التي أخطأت فيها المجموعة والعبوها مرة أخرى في المرة القادمة.',
        'أوقفوا المؤقت وأنتم تتعلمون موضوعًا، وشغّلوه للتدرّب على الاختبار.',
        'يكتب كل عضو خمسة أسئلة عن فصل في «منشئ الفئات»؛ فكتابة الأسئلة الجيدة مراجعة أيضًا.',
        'اجعلوا الجلسات قصيرة: لوحة واحدة ثم استراحة.',
        'النقاط للمتعة فقط. إذا اختلفت المجموعة على إجابة فارجعوا إلى ملاحظات المقرر، وأخبروا أستاذكم بأي سؤال يبدو خاطئًا.',
      ],
    },
  ],
}

const RULES_AR: Section[] = [
  {
    title: 'اللوحة',
    items: [
      'اختر حتى 6 فئات ومن فريقين إلى 4 فرق. لكل فئة خمسة مربعات من 100 (تمهيدي) إلى 500 (خبير)، والأصعب بنقاط أكثر.',
      'يختار المقدّم الصعوبة العامة عند الإعداد: سهل أو متوازن أو قياسي أو صعب. نقاط المربعات لا تتغير، وإنما تتغير صعوبة الأسئلة خلفها.',
      'يبدأ فريق يُختار عشوائيًا، ثم ينتقل الدور بين الفرق واحدًا تلو الآخر.',
      'عند تفعيل «العودة» يختار الفريق الأخير المربع التالي بدلًا من ذلك.',
    ],
  },
  {
    title: 'الإجابة',
    items: [
      'يقرأ المقدّم السؤال. لا يلزم أن تكون الإجابة على صيغة سؤال، وتُقبل بالعربية أو الإنجليزية أو بلغة اللعبة المعروضة.',
      'الإجابة الصحيحة: يكسب الفريق نقاط المربع.',
      'الإجابة الخاطئة: إذا كان «خصم النقاط» مفعّلًا يخسر الفريق نقاط المربع، ويمكن للفرق الأخرى المحاولة.',
      'إذا لم يعرفها أحد يعرض المقدّم الإجابة ولا يسجّل أحد.',
      'عند تشغيل المؤقت لا تبدأ الساعة إلا بعد ظهور السؤال على الشاشة.',
    ],
  },
  {
    title: 'المربعات الخاصة',
    items: [
      'يعرض كل مربع خاص اسمه أولًا، ويظهر السؤال عندما يضغط المقدّم «التالي».',
      'المربع الذهبي: نقاط مضاعفة.',
      'السرقة: الفريق الذي يجيب صحيحًا يأخذ النقاط من فريق آخر.',
      'الجمهور: يجيب أحد الحضور عن الفريق الذي اختار المربع.',
      'مكافأة السلسلة: ثلاث إجابات صحيحة متتالية تمنح الفريق 100 نقطة إضافية.',
    ],
  },
  {
    title: 'بعد اللوحة',
    items: [
      'جولة خاصة: جولة الصور، أو صح أم خطأ، أو ملف القضية، أو ترجمها، أو الشاذ بينها. 200 نقطة لكل إجابة صحيحة. وفي «تلميح بعد تلميح» كلما قلّت التلميحات التي يحتاجها الفريق زادت نقاطه.',
      'الجولة الخاطفة: 60 ثانية من الأسئلة السريعة. 100 نقطة لكل إجابة صحيحة ولا يُخصم شيء.',
      'السؤال الأخير: يكتب كل فريق إجابته سرًا. 500 نقطة لكل فريق يصيب.',
      'البطولة: عدة جولات متتالية، مثل لوحة النقاط المضاعفة، وتنتقل النقاط من جولة إلى أخرى.',
    ],
  },
  {
    title: 'الفوز',
    items: [
      'يفوز الفريق صاحب أكثر النقاط في النهاية.',
      'إذا تعادلت الفرق في الصدارة يمكن للمقدّم تشغيل كسر التعادل: سؤال واحد في كل مرة للفرق المتعادلة فقط، وأول إجابة صحيحة تربح 100 نقطة. الإجابة الخاطئة لا تكلّف شيئًا، وإذا نفدت الأسئلة تتقاسم الفرق المركز الأول.',
      'قرار المقدّم نهائي. يمكنه تعديل النتيجة يدويًا، مثلًا بعد إلغاء حكم. كل نقطة رُبحت أو خُسرت مسجّلة في سجل اللعبة، فيمكن مراجعة أي اعتراض في نهاية الجولة.',
    ],
  },
]

const TIPS_UR: typeof TIPS = {
  title: 'دہرائی کو کھیل بنائیں',
  intro: 'Get Grilled مطالعے کے گروپ کے کھیل کے طور پر بہت کام آتا ہے۔ دوستوں کے ساتھ اپنا کورس دہرانے کے لیے اسے یوں استعمال کریں۔',
  sections: [
    {
      title: 'سوالات اپنے استاد سے لیں',
      items: [
        'اپنے استاد سے اپنے کورس کی Get Grilled سوالات کی فائل مانگیں۔ یہ ایک چھوٹی سی فائل ہے جو ای میل، واٹس ایپ یا کورس کے صفحے سے شیئر ہو سکتی ہے۔',
        'شروع کی اسکرین پر «سوالات کی فائلیں» اور پھر «فائل کھولیں» دبائیں اور اسے چنیں۔ کھیل ترتیب دیتے وقت اس کے موضوعات اوپر نظر آئیں گے۔',
        'جب استاد اسی فائل کی نئی نقل بھیجیں تو اسے اسی طرح کھولیں، یہ پرانی کی جگہ لے لے گی۔',
        'اساتذہ: «سوالات کی فائلیں» اور پھر «فائل بنائیں» دبائیں۔ آپ سوالات سیدھے اسپریڈشیٹ سے چسپاں کر سکتے ہیں۔',
      ],
    },
    {
      title: 'اسے مزے دار بنائیں (اور یاد رہنے والا بھی)',
      items: [
        'چھوٹی ٹیموں میں کھیلیں اور باری باری جواب دیں تاکہ سب کو موقع ملے۔',
        'ہر جواب کے بعد کوئی بتائے کہ یہ درست کیوں ہے۔ سمجھانا یاد رکھنے کا بہترین طریقہ ہے۔',
        'شروع میں 100 اور 200 کے خانوں سے گرم ہوں، اور 500 والے اس وقت کے لیے رکھیں جب گروپ پوری طرح جم جائے۔',
        'جن سوالات میں گروپ چوک گیا انہیں لکھ لیں اور اگلی بار دوبارہ کھیلیں۔',
        'کوئی موضوع سیکھتے وقت ٹائمر بند رکھیں، اور امتحان کی مشق کے لیے چلا دیں۔',
        'ہر رکن زمرہ ساز میں کسی باب پر پانچ سوال لکھے۔ اچھے سوال لکھنا بھی دہرائی ہے۔',
        'نشستیں مختصر رکھیں: ایک بورڈ، پھر وقفہ۔',
        'نمبر صرف تفریح کے لیے ہیں۔ اگر کسی جواب پر اختلاف ہو تو کورس کے نوٹس دیکھیں، اور جو سوال غلط لگے اس کے بارے میں استاد کو بتائیں۔',
      ],
    },
  ],
}

const RULES_UR: Section[] = [
  {
    title: 'بورڈ',
    items: [
      'زیادہ سے زیادہ 6 زمرے اور 2 سے 4 ٹیمیں چنیں۔ ہر زمرے میں 100 (ابتدائی) سے 500 (ماہر) تک پانچ خانے ہیں، اور مشکل خانوں کے نمبر زیادہ ہیں۔',
      'میزبان ترتیب دیتے وقت مجموعی مشکل چنتا ہے: آسان، متوازن، معیاری یا مشکل۔ خانوں کے نمبر وہی رہتے ہیں، صرف ان کے پیچھے سوالوں کی مشکل بدلتی ہے۔',
      'پہلے ایک بے ترتیب ٹیم چنتی ہے، پھر باری ایک ایک کر کے ٹیموں میں گھومتی ہے۔',
      '«واپسی» چالو ہو تو اگلا خانہ آخری نمبر والی ٹیم چنتی ہے۔',
    ],
  },
  {
    title: 'جواب دینا',
    items: [
      'میزبان سوال پڑھ کر سناتا ہے۔ جواب سوال کی صورت میں دینا ضروری نہیں، اور انگریزی، عربی یا کھیل کی دکھائی گئی زبان سب ٹھیک ہیں۔',
      'درست جواب: ٹیم کو خانے کے نمبر ملتے ہیں۔',
      'غلط جواب: اگر «غلط جواب پر نمبر کاٹیں» چالو ہو تو ٹیم کے خانے کے نمبر کٹ جاتے ہیں۔ دوسری ٹیمیں پھر بھی کوشش کر سکتی ہیں۔',
      'اگر کوئی نہ بتا سکے تو میزبان جواب دکھا دیتا ہے اور کسی کو نمبر نہیں ملتے۔',
      'ٹائمر چالو ہو تو گھڑی تب ہی چلتی ہے جب سوال اسکرین پر آ جائے۔',
    ],
  },
  {
    title: 'خاص خانے',
    items: [
      'ہر خاص خانہ پہلے اپنا نام دکھاتا ہے۔ سوال تب آتا ہے جب میزبان «آگے» دبائے۔',
      'سنہری خانہ: دگنے نمبر۔',
      'چھیننا: درست جواب دینے والی ٹیم دوسری ٹیم سے نمبر لے لیتی ہے۔',
      'حاضرین: حاضرین میں سے کوئی اس ٹیم کی طرف سے جواب دیتا ہے جس نے خانہ چنا۔',
      'مسلسل جیت کا انعام: لگاتار تین درست جواب ٹیم کو 100 اضافی نمبر دلاتے ہیں۔',
    ],
  },
  {
    title: 'بورڈ کے بعد',
    items: [
      'خاص دور: تصویری دور، درست یا غلط، مقدمے کی فائل، ترجمہ کریں یا الگ کون ہے۔ ہر درست جواب پر 200 نمبر۔ «اشارہ بہ اشارہ» میں ٹیم کو جتنے کم اشارے چاہئیں اتنے زیادہ نمبر ملتے ہیں۔',
      'بجلی کا دور: 60 سیکنڈ کے تیز سوالات۔ ہر درست جواب پر 100 نمبر، اور کچھ نہیں کٹتا۔',
      'آخری سوال: ہر ٹیم اپنا جواب چھپا کر لکھتی ہے۔ درست جواب والی ہر ٹیم کو 500 نمبر۔',
      'ٹورنامنٹ: ایک کے بعد ایک کئی دور، جیسے دگنے نمبروں والا بورڈ۔ نمبر ایک دور سے اگلے دور میں جاتے ہیں۔',
    ],
  },
  {
    title: 'جیتنا',
    items: [
      'آخر میں سب سے زیادہ نمبروں والی ٹیم جیتتی ہے۔',
      'اگر سب سے اوپر ٹیمیں برابر ہوں تو میزبان ٹائی بریکر کھیلا سکتا ہے: صرف برابر ٹیموں کے لیے ایک وقت میں ایک سوال، اور پہلا درست جواب 100 نمبر جیتتا ہے۔ غلط جواب پر کچھ نہیں کٹتا۔ سوال ختم ہو جائیں تو ٹیمیں پہلی پوزیشن بانٹ لیتی ہیں۔',
      'میزبان کا فیصلہ حتمی ہے۔ میزبان ہاتھ سے نمبر درست کر سکتا ہے، مثلاً کوئی فیصلہ بدلنے کے بعد۔ جیتا اور ہارا ہر نمبر کھیل کے ریکارڈ میں ہے، اس لیے دور کے آخر میں کسی اعتراض کی جانچ ہو سکتی ہے۔',
    ],
  },
]

const TIPS_TR: typeof TIPS = {
  title: 'Tekrarı oyuna dönüştürün',
  intro: 'Get Grilled bir çalışma grubu oyunu olarak çok işe yarar. Dersinizi arkadaşlarınızla tekrar etmek için şöyle kullanın.',
  sections: [
    {
      title: 'Soruları hocanızdan alın',
      items: [
        'Hocanızdan dersiniz için Get Grilled soru dosyasını isteyin. E-posta, WhatsApp ya da ders sayfasıyla paylaşılabilen tek bir küçük dosyadır.',
        'Başlangıç ekranında Soru dosyaları\'na, sonra Dosya aç\'a basıp dosyayı seçin. Oyunu kurarken konuları en üstte görünür.',
        'Hocanız aynı dosyanın daha yeni bir kopyasını gönderirse aynı şekilde açın; eskisinin yerini alır.',
        'Hocalar: Soru dosyaları\'na, sonra Dosya yap\'a basın. Soruları doğrudan bir tablodan yapıştırabilirsiniz.',
      ],
    },
    {
      title: 'Eğlenceli (ve akılda kalıcı) yapın',
      items: [
        'Küçük takımlar hâlinde oynayın ve sırayla cevap verin, herkes söz alsın.',
        'Her cevaptan sonra biri neden doğru olduğunu açıklasın. Açıklamak, hatırlamanın en iyi yoludur.',
        'Isınmak için oturuma 100 ve 200\'lük karelerle başlayın. 500\'lükleri grup iyice ısındığında açın.',
        'Grubun bilemediği soruları not edin ve bir dahaki sefere tekrar oynayın.',
        'Bir konuyu öğrenirken süreyi kapatın, sınava hazırlanırken açın.',
        'Her üye Kategori oluşturucu\'da bir bölüm hakkında beş soru yazsın. İyi soru yazmak da tekrardır.',
        'Oturumları kısa tutun: bir tahta, sonra mola.',
        'Puanlar sadece eğlence için. Grup bir cevapta anlaşamazsa ders notlarınıza bakın ve yanlış görünen soruyu hocanıza bildirin.',
      ],
    },
  ],
}

const RULES_TR: Section[] = [
  {
    title: 'Tahta',
    items: [
      'En fazla 6 kategori ve 2 ile 4 arası takım seçin. Her kategoride 100\'den (ısınma) 500\'e (uzman) beş kare vardır; zor kareler daha değerlidir.',
      'Sunucu kurulumda genel zorluğu seçer: Kolay, Dengeli, Standart veya Zor. Karelerdeki puanlar aynı kalır; yalnızca arkalarındaki soruların zorluğu değişir.',
      'Önce rastgele bir takım seçer, sonra sıra takımlar arasında tek tek döner.',
      'Geri dönüş açıksa sıradaki kareyi son sıradaki takım seçer.',
    ],
  },
  {
    title: 'Cevap verme',
    items: [
      'Sunucu soruyu okur. Cevabın soru biçiminde olması gerekmez; İngilizce, Arapça ya da oyunun gösterildiği dil olabilir.',
      'Doğru cevap: takım karenin puanını kazanır.',
      'Yanlış cevap: “Yanlış cevaplarda puan düş” açıksa takım karenin puanını kaybeder. Diğer takımlar yine deneyebilir.',
      'Kimse bilemezse sunucu cevabı gösterir ve kimse puan almaz.',
      'Süre açıksa saat ancak soru ekranda görününce başlar.',
    ],
  },
  {
    title: 'Özel kareler',
    items: [
      'Her özel kare önce adını gösterir. Soru, sunucu Sıradaki\'ne basınca gelir.',
      'Altın kare: çift puan.',
      'Çalma: doğru cevap veren takım puanları başka bir takımdan alır.',
      'Seyirci: kareyi seçen takım adına seyircilerden biri cevap verir.',
      'Seri bonusu: arka arkaya üç doğru cevap takıma 100 ek puan kazandırır.',
    ],
  },
  {
    title: 'Tahtadan sonra',
    items: [
      'Özel tur: resim turu, doğru mu yanlış mı, dava dosyası, çevir bakalım veya farklı olanı bul. Her doğru cevap 200 puan. İpucu ipucu turunda takım ne kadar az ipucuyla bilirse o kadar çok puan alır.',
      'Şimşek turu: 60 saniyelik hızlı sorular. Her doğru cevap 100 puan, puan düşülmez.',
      'Final sorusu: her takım cevabını gizlice yazar. Doğru bilen her takıma 500 puan.',
      'Turnuva: çift puanlı tahta gibi art arda birkaç tur. Puanlar turdan tura aktarılır.',
    ],
  },
  {
    title: 'Kazanma',
    items: [
      'Sonunda en çok puanı olan takım kazanır.',
      'Takımlar zirvede berabereyse sunucu eşitlik bozma oynatabilir: yalnızca berabere takımlara her seferinde bir soru, ilk doğru cevap 100 puan kazanır. Yanlış cevap bir şey kaybettirmez. Sorular biterse takımlar birinciliği paylaşır.',
      'Sunucunun kararı kesindir. Sunucu bir puanı elle düzeltebilir, örneğin bir karar değiştirildikten sonra. Kazanılan ve kaybedilen her puan oyun kaydındadır, böylece bir itiraz turun sonunda kontrol edilebilir.',
    ],
  },
]

const WORDS: Record<Lang, { close: string; openFiles: string; gotIt: string; howTo: string; rules: string; studyTips: string; buzzers: string; buzzQ: string; buzzLink: string; buzzPrint: string; comp: string; compQ: string; compLink: string; compWhat: string }> = {
  en: { close: 'Close', openFiles: 'Open question files', gotIt: 'Got it, let’s play', howTo: 'How to play', rules: 'Rules', studyTips: 'Study group tips', buzzers: 'Buzzers', buzzQ: 'Using a buzzer box or the Raspberry Pi?', buzzLink: 'Open the setup guide with pictures', buzzPrint: '(it prints too).', comp: 'Competition rules', compQ: 'Entering the PMU competition?', compLink: 'Read the official competition rules', compWhat: '(teams, divisions, judges, prizes and privacy).' },
  ar: { close: 'إغلاق', openFiles: 'افتح ملفات الأسئلة', gotIt: 'فهمت، لنلعب', howTo: 'طريقة اللعب', rules: 'القواعد', studyTips: 'نصائح لمجموعة المذاكرة', buzzers: 'الأجراس', buzzQ: 'تستخدم صندوق الأجراس أو جهاز راسبيري باي؟', buzzLink: 'افتح دليل التركيب المصوّر (بالإنجليزية)', buzzPrint: '(ويمكن طباعته).', comp: 'قواعد المسابقة', compQ: 'ستشارك في مسابقة الجامعة؟', compLink: 'اقرأ القواعد الرسمية للمسابقة (بالإنجليزية)', compWhat: '(الفرق، الأقسام، الحكام، الجوائز والخصوصية).' },
  ur: { close: 'بند کریں', openFiles: 'سوالات کی فائلیں کھولیں', gotIt: 'سمجھ گئے، کھیلتے ہیں', howTo: 'کھیلنے کا طریقہ', rules: 'قواعد', studyTips: 'مطالعے کے گروپ کے لیے مشورے', buzzers: 'بزر', buzzQ: 'بزر باکس یا راسبیری پائی استعمال کر رہے ہیں؟', buzzLink: 'تصویروں والی ترتیب کی گائیڈ کھولیں (انگریزی میں)', buzzPrint: '(اسے پرنٹ بھی کیا جا سکتا ہے)۔', comp: 'مقابلے کے قواعد', compQ: 'یونیورسٹی کے مقابلے میں حصہ لے رہے ہیں؟', compLink: 'مقابلے کے سرکاری قواعد پڑھیں (انگریزی میں)', compWhat: '(ٹیمیں، گروپ، جج، انعامات اور رازداری)۔' },
  tr: { close: 'Kapat', openFiles: 'Soru dosyalarını aç', gotIt: 'Anladım, oynayalım', howTo: 'Nasıl oynanır', rules: 'Kurallar', studyTips: 'Çalışma grubu ipuçları', buzzers: 'Butonlar', buzzQ: 'Buton kutusu ya da Raspberry Pi mi kullanıyorsunuz?', buzzLink: 'Resimli kurulum rehberini açın (İngilizce)', buzzPrint: '(yazdırılabilir).', comp: 'Yarışma kuralları', compQ: 'Üniversite yarışmasına mı katılıyorsunuz?', compLink: 'Resmî yarışma kurallarını okuyun (İngilizce)', compWhat: '(takımlar, gruplar, jüri, ödüller ve gizlilik).' },
}
const TIPS_ALL: Record<Lang, typeof TIPS> = { en: TIPS, ar: TIPS_AR, ur: TIPS_UR, tr: TIPS_TR }
const RULES_ALL: Record<Lang, Section[]> = { en: RULES, ar: RULES_AR, ur: RULES_UR, tr: RULES_TR }
/** The Rules button's word in each language. */
export const rulesWord = (lang: Lang) => WORDS[lang].rules

function Sections({ list }: { list: Section[] }) {
  return (
    <>
      {list.map((s) => (
        <section key={s.title}>
          <h2>{s.title}</h2>
          <ul>
            {s.items.map((i) => (
              <li key={i}>{i}</li>
            ))}
          </ul>
        </section>
      ))}
    </>
  )
}

function GuideDialog({ id, title, children, actions, onClose, lang }: { id: string; title: string; children: React.ReactNode; actions: React.ReactNode; onClose: () => void; lang: Lang }) {
  const ref = useRef<HTMLDivElement>(null)
  useDialog(ref, onClose)
  return (
    <div className="legal-backdrop" onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className="legal-panel guide" role="dialog" aria-modal="true" aria-labelledby={`${id}-title`} ref={ref} data-testid={id} dir={dirOf(lang)} lang={lang}>
        <div className="legal-head">
          <h1 id={`${id}-title`}>{title}</h1>
          <button className="ghost" onClick={onClose} aria-label={WORDS[lang].close}>
            ✕
          </button>
        </div>
        <div className="legal-body">{children}</div>
        <div className="legal-actions">{actions}</div>
      </div>
    </div>
  )
}

/** First-visit tips for studying together. Closing it in any way counts as seen. */
export function TipsDialog({ onClose, onOpenFiles, lang }: { onClose: () => void; onOpenFiles: () => void; lang: Lang }) {
  const tips = TIPS_ALL[lang]
  const w = WORDS[lang]
  return (
    <GuideDialog
      id="tips"
      title={tips.title}
      lang={lang}
      onClose={onClose}
      actions={
        <>
          <button className="btn alt" onClick={onOpenFiles} data-testid="tips-files">
            {w.openFiles}
          </button>
          <button className="btn" onClick={onClose} data-autofocus data-testid="tips-close">
            {w.gotIt}
          </button>
        </>
      }
    >
      <p>{tips.intro}</p>
      <Sections list={tips.sections} />
    </GuideDialog>
  )
}

/** The rules of the game, from the Rules button at the top of the title screen. */
export function RulesDialog({ onClose, onTips, lang }: { onClose: () => void; onTips: () => void; lang: Lang }) {
  const w = WORDS[lang]
  return (
    <GuideDialog
      id="rules"
      title={w.howTo}
      lang={lang}
      onClose={onClose}
      actions={
        <>
          <button className="btn alt" onClick={onTips} data-testid="rules-tips">
            {w.studyTips}
          </button>
          <button className="btn" onClick={onClose} data-autofocus data-testid="rules-close">
            {w.close}
          </button>
        </>
      }
    >
      <Sections list={RULES_ALL[lang]} />
      <section>
        <h2>{w.comp}</h2>
        <p>
          {w.compQ}{' '}
          <a href="rules.html" target="_blank" rel="noopener" data-testid="rules-competition">
            {w.compLink}
          </a>{' '}
          {w.compWhat}
        </p>
      </section>
      <section>
        <h2>{w.buzzers}</h2>
        <p>
          {w.buzzQ}{' '}
          <a href="buzzer-guide.html" target="_blank" rel="noopener" data-testid="rules-buzzer-guide">
            {w.buzzLink}
          </a>{' '}
          {w.buzzPrint}
        </p>
      </section>
    </GuideDialog>
  )
}
