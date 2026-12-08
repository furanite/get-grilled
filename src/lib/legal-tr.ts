/**
 * Turkish Terms, Privacy Notice and consent words for Get Grilled. A translation for convenience (machine-drafted;
 * a fluent Turkish reader should check it): clause 17 says the Arabic version prevails, as it does for the English.
 */
import type { Clause, LegalDoc } from './legal'

const APP = 'Get Grilled'

export function termsTr(owner: string, version: string, effective: string, year: number, photoLines: string[]): LegalDoc {
  const clauses: Clause[] = [
    { title: '1. Biz kimiz.', body: [`${APP} ("Oyun"), ${owner} ("biz") tarafından işletilir.`] },
    { title: '2. Bu Koşulları kabul etmek.', body: ['Kutuyu işaretleyip Kabul et düğmesine basarak ya da Oyunu kullanarak bu Koşulları ve Gizlilik Bildirimini kabul etmiş olursunuz. Kabul etmiyorsanız Oyunu kullanmayın. 18 yaşından küçükseniz, sizin adınıza bir ebeveyn, vasi ya da öğretmeniniz kabul etmelidir.'] },
    { title: '3. Oyun nedir.', body: ['Oyun eğlence, alıştırma ve dostça yarışma için ücretsiz bir bilgi yarışması oyunudur. Bir sınav, notlandırma ya da değerlendirme aracı değildir ve içinde elde edilen sonuçların resmî bir geçerliliği yoktur.'] },
    { title: '4. Sorular ve cevaplar.', body: ['Hazır sorular genel ilgi için sunulur; hatalar, güncelliğini yitirmiş bilgiler ya da birden fazla kabul edilebilir cevap içerebilir. Hiçbir soru, cevap, puan veya sonucun doğru ya da eksiksiz olduğunu garanti etmeyiz. Her oyunda ya da yarışmada sunucunun kararı kesindir.'] },
    { title: '5. Derslerde ve yarışmalarda kullanım.', body: ['Oyunu not, derece, ödül ya da herhangi bir resmî sonuç için kullanırsanız bunu kendi sorumluluğunuzda yaparsınız. Soruları gözden geçirmek, kuralları belirlemek, anlaşmazlıkları çözmek ve sonuçları kontrol etmek sizin sorumluluğunuzdadır. Hiçbir not, derece, sıralama, ödül ya da akademik sonuçtan sorumlu değiliz.'] },
    {
      title: '6. Sizin içeriğiniz.',
      body: ['Oluşturduğunuz, içe aktardığınız, dışa aktardığınız ya da paylaştığınız kategorilerden, sorulardan, resimlerden, soru dosyalarından ve diğer dosyalardan ("Sizin İçeriğiniz") siz sorumlusunuz. Şu nitelikte içerik oluşturmamalı ya da paylaşmamalısınız:'],
      list: [
        'Suudi Arabistan Krallığı ya da yaşadığınız yerin yasalarına göre yasa dışı olan;',
        'dine, genel ahlaka ya da kamu düzenine aykırı olan veya nefret içeren, hakaret eden ya da karalayan;',
        'kullanma hakkınız olmayan materyali kopyalayan, örneğin televizyon programlarından, kitaplardan ya da başka oyunlardan alınmış sorular veya kullanma izniniz olmayan resimler;',
        'birinin kişisel bilgilerini ya da fotoğrafını onun izni olmadan içeren.',
      ],
      after: ['Sizin İçeriğinizin sahibi siz olmaya devam edersiniz. Onu incelemeyiz ve ondan sorumlu değiliz.'],
    },
    { title: '7. Kaydedilen veriler.', body: ['Oyunlar, turnuvalar, kategoriler, resimler ve soru dosyası taslakları yalnızca tarayıcınızda kaydedilir. Tarayıcınızı temizlemek, gizli modu kullanmak ya da cihaz değiştirmek bunları silebilir. Bir kopya saklamak için kategoriyi dışa aktarın ya da soru dosyasını indirin. Kaybolan verilerden sorumlu değiliz.'] },
    { title: '8. Sağlık ve güvenlik.', body: ['Oyun parlak, hareketli ve ışıltılı görsel efektler kullanır. Sizde ya da izleyenlerden birinde epilepsi veya ışığa duyarlılık varsa Efektleri azalt seçeneğini kullanın ya da oynamayın. Kendinizi iyi hissetmezseniz oynamayı hemen bırakın.'] },
    { title: '9. Garanti yoktur.', body: ['Oyun, açık ya da örtülü hiçbir garanti olmaksızın "olduğu gibi" ve "mevcut olduğu sürece" sunulur; buna belirli bir amaca uygunluk, doğruluk ya da kesintisiz erişim de dahildir. Oyunu istediğimiz zaman değiştirebilir, askıya alabilir ya da durdurabiliriz.'] },
    { title: '10. Sorumluluğun sınırlandırılması.', body: ['Yasanın izin verdiği en geniş ölçüde, biz, iş birliği yaptığımız kişiler ve Oyunu barındıran ya da kullanan herhangi bir kurum, Oyunu kullanmanızdan ya da kullanamamanızdan doğan hiçbir türden kayıp veya zarardan sorumlu değildir. Buna doğrudan, dolaylı, arızi ya da sonuç olarak ortaya çıkan kayıplar ile not, derece, akademik durum, ödül, veri, zaman ya da fırsat kaybı dahildir. Bu Koşullardaki hiçbir şey, dolandırıcılık, kasıtlı zarar ya da ağır ihmal sorumluluğu dahil, yasayla hariç tutulamayan bir sorumluluğu hariç tutmaz.'] },
    { title: '11. Tazminat.', body: ['Sizin İçeriğiniz ya da bu Koşulları ihlal etmeniz nedeniyle bize karşı ileri sürülen her türlü talebi, kaybı veya masrafı karşılamayı kabul edersiniz.'] },
    { title: '12. Mülkiyet.', body: [`Oyunun adı, logosu, tasarımı, kodu, animasyonları ve hazır soruları ${owner}'a aittir, © ${year}. Oyunu kullanabilir ve dışa aktarılan dosyaları ticari olmayan amaçlarla paylaşabilirsiniz. Yazılı izin olmadan Oyunu ya da hazır soru setlerini kopyalayamaz, satamaz veya yeniden yayımlayamazsınız.`] },
    { title: '13. Bağımsızlık.', body: [`${APP} bağımsız bir oyundur. Herhangi bir televizyon programı, yayın kuruluşu ya da oyun şirketiyle bağlantılı değildir, onlar tarafından desteklenmez. Oyunu kullanan herhangi bir üniversite ya da etkinlik, aksi yazılı olarak belirtilmedikçe bunu bağımsız olarak yapar.`] },
    { title: '14. Kumar yoktur.', body: ['Oyundaki puanların parasal değeri yoktur. Oyunu bahis için ya da insanların oyunun belirlediği bir ödül için giriş ücreti ödediği herhangi bir yarışma için kullanmamalısınız.'] },
    { title: '15. Değişiklikler.', body: ['Bu Koşulları güncelleyebiliriz. Güncellediğimizde sürüm numarasını değiştirir ve sizden yeniden kabul etmenizi isteriz.'] },
    { title: '16. Uygulanacak hukuk.', body: ['Bu Koşullar Suudi Arabistan Krallığı yasalarına tabidir. Yaşadığınız yerin yasası size orada dava açma hakkı vermedikçe, anlaşmazlıklar Doğu Bölgesi\'ndeki yetkili mahkemelere gider.'] },
    { title: '17. Bölünebilirlik ve dil.', body: ['Bu Koşulların herhangi bir bölümü uygulanamazsa geri kalanı yürürlükte kalır. Bu Koşullar Arapça ve İngilizce olarak sunulur; aralarında fark olursa Arapça metin geçerlidir. Bu Türkçe çeviri yalnızca kolaylık içindir.'] },
    { title: '18. İçerikle ilgili sorular.', body: ['Bir soru ya da içerik hakkında sorunuz mu var? Oyun sunucunuza söyleyin.'] },
    { title: '19. Ses kaynakları.', body: ['Açılış müziklerindeki ve bazı oyun seslerindeki (yanlış cevap sesi gibi) kaydedilmiş çalgı notaları üç kaynaktan gelir. Korno, trombon, tuba, keman, çello, timpani ve büyük davul notaları Versilian Studios VSCO 2 Community Edition kitaplığından, tahta blok ve klaves ise Versilian Community Sample Library (VCSL) kitaplığından gelir; ikisi de kamu malıdır (CC0). Trompet, arp, ksilofon ve piyano notaları Nicholaus Brosowsky\'nin tonejs-instruments koleksiyonundan gelir (nbrosowsky, github.com/nbrosowsky/tonejs-instruments) ve Creative Commons Atıf 3.0 (CC BY 3.0, creativecommons.org/licenses/by/3.0) lisansıyla kullanılır. Bu notaları kırptık, yumuşattık, MP3\'e dönüştürdük ve yeni parçalar hâline getirdik. Diğer tüm sesleri Oyunun kendisi üretir.'] },
    {
      title: '20. Fotoğraf kaynakları.',
      body: ['Simge yapıların fotoğrafları ve ünlü kişilerin portreleri Wikimedia Commons\'tan gelir. Her biri gösterilen lisansla kullanılmış, yeniden boyutlandırılmış ya da kırpılmıştır. Bir portre yalnızca oyuncuların o kişinin adını söyleyebilmesi için gösterilir; o kişinin Oyunu desteklediği ya da Oyunla bir bağı olduğu anlamına gelmez. CC BY-SA lisanslı fotoğraflar o lisansa tabi kalır. Bunlar bize ait değildir ve 12. madde bunlara uygulanmaz.'],
      list: photoLines,
    },
  ]
  return { title: `${APP} Şartlar ve Koşullar`, meta: `Sürüm ${version} · Yürürlük ${effective}`, clauses }
}

export function privacyTr(version: string, effective: string): LegalDoc {
  const clauses: Clause[] = [
    { title: 'Ne topluyoruz.', body: [`Hiçbir şey. ${APP}'da hesap, analiz aracı ya da izleme yoktur. Oyunlarınızı, takım adlarınızı, üye adlarını, puanları, kategorileri, resimleri veya soru dosyalarını ne bize ne de başka birine gönderir.`] },
    { title: 'Cihazınızda ne saklanır.', body: ['Şunlar tarayıcınızın yerel depolama alanında saklanır: ayarlarınız; kategorileriniz ve onlara eklediğiniz resimler; soru dosyası taslağınız; hazır sorularda yaptığınız değişiklikler ve hangilerinin daha önce oynandığı (tekrar etmesinler diye); takım adları, puanlar, turnuva ve kategori oylaması dahil kaydedilmiş oyununuz; takım tanıtımları için eklerseniz takım üyelerinin adları, görevleri ve eğlenceli bilgileri; oyun kaydı (her soruyu hangi takımın doğru ya da yanlış cevapladığı ve puanlar); yarışma tablosu (takım adları ve her oyunu kimin kazandığı); bekleme ekranının etkinlik adı, başlangıç saati ve logoları; işaretlediğiniz sorular; görünüm seçenekleriniz; çalışma ipuçlarını görüp görmediğiniz; ve kabul ettiğiniz Koşulların sürümü ve tarihi. Tarayıcınız ayrıca Oyunun internetsiz çalışması için kendi dosyalarının bir kopyasını tutar; bu kopya hiçbir bilginizi içermez. Bunlar siz temizleyene kadar cihazınızda kalır. Takım adlarına, üye bilgilerine ya da sorulara öğrenci numarası veya telefon numarası gibi kişisel bilgiler yazmaktan kaçının.'] },
    { title: 'Büyük ekran.', body: ['Seyirci penceresi aynı bilgisayarda açılır ve takım adlarını, puanları ve eklerseniz takım üyelerinin adlarını, görevlerini ve eğlenceli bilgilerini gösterir. Bunu göstermek için internet üzerinden hiçbir şey gönderilmez. Başkalarının adlarını ya da bilgilerini yazarsanız önce onlara sorun; bir oyunu filme almadan, fotoğraflamadan ya da yayınlamadan önce izinlerini alın.'] },
    { title: `${APP} Canlı (Raspberry Pi).`, body: ['Bir etkinlikte sunucu Oyunu yerel bir ağda bir Raspberry Pi\'den yönetebilir; takım tabletleri, bir projektör ve seyirci telefonları ona bağlanır. Pi bize değil, organizatöre aittir ve üzerindeki hiçbir şey bize gönderilmez. Sunucu PIN\'ini (yalnızca karıştırılmış bir özet olarak) ve cihaz bağlantılarını ait oldukları takım adlarıyla birlikte Pi\'deki dosyalarda tutar; puanlar ve seyirci cevapları dahil diğer her şeyi etkinlik bitene kadar yalnızca bellekte tutar. Her cihaz, yalnızca kendi yerine yeniden katılmasını sağlayan bir çerez alır. Seyirci telefonları ad, kayıt ya da kişisel bilgi olmadan katılır. Pi\'nin sistem kaydı, organizatörün kötüye kullanımı fark edebilmesi için sunucu olarak giriş yapan ya da bir takım veya projektör bağlantısını açan cihazın yerel ağ adresini kaydeder; bu kaydın ne kadar tutulacağına organizatör karar verir.'] },
    { title: 'Sesli okuma.', body: ['"İpuçlarını sesli oku" seçeneğini açarsanız cihazınızın kendi sesi her ipucunu okur. Bazı tarayıcılar okunan metni (yalnızca ipucunu, asla adları ya da puanları değil) sese dönüştürmek için kendi konuşma hizmetlerine gönderir. Siz açmadıkça kapalıdır.'] },
    { title: 'İndirdiğiniz ya da açtığınız dosyalar.', body: ['Dışa aktarılan bir kategori ya da soru dosyası, içine koyduğunuz her şeyi içerir; resimler ve soru dosyasında başlık, "Hazırlayan" adı ve not da dahil. Yazdırdığınız ya da indirdiğiniz bir oyun kaydı takım adlarını, soruları, cevapları ve sonuçları içerir. Gönderdiğiniz herkes hepsini okuyabilir. Bir dosyayı açtığınızda Oyun onu yalnızca tarayıcınızda okur; hiçbir yere yüklenmez.'] },
    { title: 'Üçüncü taraflar.', body: ['Oyun, Amerika Birleşik Devletleri\'nde GitHub, Inc. tarafından işletilen GitHub Pages üzerinde barındırılır. Tarayıcınız Oyunu yüklediğinde GitHub, GitHub Gizlilik Bildirimi kapsamında IP adresiniz gibi temel teknik bilgileri kaydedebilir. Oyunun soruları, sesleri ve yazı tipleri aynı siteden sunulur, bu yüzden başka hiçbir hizmet bilgilerinizi almaz.'] },
    { title: 'Haklarınız.', body: ['Suudi Arabistan Kişisel Verilerin Korunması Kanunu kapsamında kişisel verilerinizin nasıl kullanıldığını bilme, onlara erişme, onları düzeltme, silinmesini isteme ve onayınızı geri çekme hakkınız vardır. Oyun verilerinizi yalnızca cihazınızda tuttuğu için bunların hepsini kendiniz yapabilirsiniz: Oyunda görebilir ve değiştirebilirsiniz, tarayıcınızda bu sitenin verilerini temizleyerek her şeyi istediğiniz zaman silebilirsiniz. Bir sunucu adınızı kendi oyununa yazdıysa, değiştirmesini ya da kaldırmasını sunucudan isteyin.'] },
    { title: 'Değişiklikler.', body: ['Örneğin çevrimiçi sıralama tabloları için herhangi bir bilgi toplamaya başlarsak bu bildirimi güncelleriz ve hiçbir şey toplanmadan önce sizden kabul etmenizi isteriz.'] },
  ]
  return { title: `${APP} Gizlilik Bildirimi`, meta: `Sürüm ${version} · Yürürlük ${effective}`, clauses }
}

export const consentTr = {
  title: `${APP}'a hoş geldiniz`,
  intro: 'Oynamadan önce lütfen Koşullarımızı okuyup kabul edin.',
  points: [
    `${APP} eğlence ve alıştırma için bir bilgi yarışması oyunudur. Bir sınav ya da resmî değerlendirme aracı değildir.`,
    'Sorular ve cevaplar hata içerebilir. Oyun not vermek için kullanılırsa soruları ve sonuçları kontrol etmek sunucunun ya da öğretmenin sorumluluğundadır.',
    'Yasanın izin verdiği en geniş ölçüde, oyunun kullanımından doğan hiçbir türden kayıp veya zarardan, kaybedilen notlar, dereceler, ödüller ya da kaydedilmiş veriler dahil, sorumlu değiliz.',
    'Oluşturduğunuz, içe aktardığınız ya da paylaştığınız kategorilerden ve sorulardan siz sorumlusunuz.',
    'Oyunlarınız, kategorileriniz ve resimleriniz yalnızca bu tarayıcıda kaydedilir. Hesap ya da kişisel bilgi toplamayız.',
  ],
  warnTitle: 'Işığa duyarlılık uyarısı:',
  warn: 'Bu oyun parlak, hareketli ve ışıltılı efektler kullanır. Sizde ya da izleyenlerden birinde epilepsi veya ışığa duyarlılık varsa ayarlardan Efektleri azalt seçeneğini açın ya da oynamayın.',
  reduceNow: 'Efektleri şimdi azalt',
  agreeA: '',
  terms: 'Şartlar ve Koşullar',
  and: ' ile ',
  privacy: 'Gizlilik Bildirimi',
  agreeB: '\'ni okudum ve kabul ediyorum.',
  decline: 'Reddet',
  accept: 'Kabul et ve oyna',
  declined: `${APP} oynamak için Koşulları kabul etmeniz gerekir.`,
  backToSummary: 'Geri',
  arabicPrevails: 'Koşullar Arapça ve İngilizce olarak sunulur; bu Türkçe çeviri kolaylık içindir. Aralarında fark olursa Arapça metin geçerlidir.',
  close: 'Kapat',
  report: 'Bir cevabın yanlış olduğunu mu düşünüyorsunuz? Sunucunuza söyleyin. Sunucunun kararı kesindir.',
  reduceFx: 'Efektleri azalt',
}
