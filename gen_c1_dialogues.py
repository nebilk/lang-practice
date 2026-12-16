import sqlite3

conn = sqlite3.connect("data/lang-practice.db")
cur = conn.cursor()

deleted = cur.execute("DELETE FROM dialogue_lines WHERE cefr = 'c1'").rowcount
print(f"Silinen C1 satir: {deleted}")

scenario_ids = {}
for row in cur.execute("SELECT id, slug FROM dialogue_scenarios ORDER BY sort_order"):
    scenario_ids[row[1]] = row[0]

def make_lines(dialogue_no, lines):
    result = []
    for i, (speaker, en, tr) in enumerate(lines, 1):
        result.append((dialogue_no, speaker, 'c1', en, tr, i))
    return result

C1 = {
    "sokak": [
        make_lines(1, [
            ("A", "The gentrification of this neighborhood is concerning.", "Bu mahallenin gentrifikasyonu endişe verici."),
            ("B", "Long-time residents are being priced out.", "Yıllardır yaşayan sakinler dışarı itiliyor."),
            ("A", "Rents have doubled in just three years.", "Kiralıklar sadece üç yılda iki katına çıktı."),
            ("B", "Local businesses can't afford the new rates.", "Yerel işletmeler yeni fiyatları karşılamıyor."),
            ("A", "The city needs affordable housing policies.", "Şehre uygun fiyatlı konut politikaları gerekiyor."),
            ("B", "Otherwise the community will lose its character.", "Aksi takdirde topluluk karakterini kaybedecek."),
            ("A", "I've lived here my whole life.", "Burası hayatım boyunca yaşamış bir yer."),
            ("B", "It's heartbreaking to watch it change.", "Değişmesini görmek kalp kıran."),
        ]),
        make_lines(2, [
            ("A", "The new recycling program starts next month.", "Yeni geri dönüşüm programı ay başında başlıyor."),
            ("B", "What materials will be accepted?", "Hangileri kabul edilecek?"),
            ("A", "Plastic, glass, paper, and metal containers.", "Plastik, cam, kağıt ve metal kaplar."),
            ("B", "Do residents need to sort everything themselves?", "Sakinlerin her şeyi kendilerini ayırıp ayıracakları?"),
            ("A", "Yes, separate bins for each material type.", "Evet, her materyal türü için ayrı kutular."),
            ("B", "Collection will be every other week.", "Toplama her iki haftada bir olacak."),
            ("A", "I hope people actually participate.", "İnsanların gerçekten katılmasını umuyorum."),
            ("B", "Education campaigns will help increase awareness.", "Eğitim kampanyaları bilinçlendirmeyi artıracak."),
        ]),
        make_lines(3, [
            ("A", "I witnessed a hit-and-run accident yesterday.", "Dun bir kaçınıp kaçan kaza gördüm."),
            ("B", "Did you call the police immediately?", "Hemen polisi aradın mı?"),
            ("A", "Yes, and I gave them the license plate number.", "Evet, plaka numarasını verdim."),
            ("B", "Was anyone injured in the accident?", "Kazada yaralı oldu mu?"),
            ("A", "Fortunately, only minor injuries.", "Neyse ki, yalnız hafif yaralanmalar."),
            ("B", "Your statement could help catch the driver.", "Sözün şoförü yakalamada yardımcı olabilir."),
            ("A", "I hope justice is served.", "Adaletin karşılandığını umuyorum."),
            ("B", "Thank you for being a responsible citizen.", "Sorumluy bir vatandaş olduğunuz için teşekkürler."),
        ]),
        make_lines(4, [
            ("A", "The street noise at night is unbearable.", "Gece sokak gürültüsü dayanılmaz."),
            ("B", "Have you contacted the building manager?", "Bina müdürü ile iletişime geçtin mi?"),
            ("A", "Yes, but nothing has changed.", "Evet, ancak bir şey değişmedi."),
            ("B", "Maybe we should start a petition.", "Belki bir başvuru imzalaması başlatmalıyız."),
            ("A", "That's a good idea. I'll talk to the neighbors.", "İyi bir fikir. Komşularla konuşacağım."),
            ("B", "Noise pollution affects everyone's health.", "Gürültü kirliliği herkesin sağlığını etkiler."),
            ("A", "The city should enforce quiet hours.", "Şehrin sessiz saatleri uygulaması gerekiyor."),
            ("B", "Let's present this at the next council meeting.", "Bunu bir sonraki belediye toplantısında sunalım."),
        ]),
    ],
    "is": [
        make_lines(1, [
            ("A", "The quarterly earnings report exceeded expectations.", "Çeyrek gelir raporu beklentileri aştı."),
            ("B", "What contributed to the strong performance?", "Güçlü performansa ne neden oldu?"),
            ("A", "Increased demand in emerging markets.", "Gelişmeyen pazarlarda talep artışı."),
            ("B", "Were there any areas of concern?", "Endişe verici bir alan oldu mu?"),
            ("A", "Supply chain disruptions in Asia.", "Asya'daki tedarik zinciri kesintileri."),
            ("B", "How are you addressing that?", "Buna nasıl çözüm üretiyorsunuz?"),
            ("A", "We're diversifying our supplier base.", "Tedarikçi tabanımızı çeşitlendiriyoruz."),
            ("B", "That's a smart long-term strategy.", "Akıllı bir uzun vadeli strateji."),
        ]),
        make_lines(2, [
            ("A", "I'd like to propose a four-day work week.", "Dört günlük çalışma haftası önermek istiyorum."),
            ("B", "How would that affect productivity?", "Üretkenliği nasıl etkileyeceğini?"),
            ("A", "Studies show productivity often increases.", "Çalışmalara göre üretkenlik çoğu zaman artıyor."),
            ("B", "What about client coverage?", "Müşteri kapsamı ne olacak?"),
            ("A", "We'd stagger schedules to ensure coverage.", "Kapsamı sağlamak için programları dağıtacağız."),
            ("B", "I'd need to discuss this with HR first.", "Önce İK ile konuşmam gerekecek."),
            ("A", "I've prepared a detailed proposal.", "Detaylı bir teklif hazırladım."),
            ("B", "Send it over and we'll schedule a meeting.", "Gönderin ve bir toplantı planlayalım."),
        ]),
        make_lines(3, [
            ("A", "The merger between the two companies is final.", "İki şirket arasında birleşme tamamlandı."),
            ("B", "What does this mean for employees?", "Çalışanlar için ne anlama geliyor?"),
            ("A", "Some roles will be redundant.", "Bazı rollere ihtiyaç kalmayacak."),
            ("B", "Will there be severance packages?", "Ayrılık ödemeleri olacak mı?"),
            ("A", "Yes, based on years of service.", "Evet, hizmet yılına göre."),
            ("B", "When will employees be notified?", "Çalışanlar ne zaman bilgilendirilecek?"),
            ("A", "Within the next two weeks.", "İki hafta içinde."),
            ("B", "This is a difficult transition for everyone.", "Bu herkes için zor bir geçiş."),
        ]),
        make_lines(4, [
            ("A", "I need to dispute this invoice charge.", "Bu fatura ücretini itiraz etmek istiyorum."),
            ("B", "Which charge seems incorrect?", "Hangi ücret yanlış görünüyor?"),
            ("A", "The data overage fee from last month.", "Geçtiğim ayın veri aşım ücreti."),
            ("B", "Let me pull up your account details.", "Hesap detaylarınızı gösteriyorum."),
            ("A", "I was charged for data I never used.", "Kullanmadığım veri için ücretlendirildim."),
            ("B", "I'll issue a credit for the disputed amount.", "İtiraz edilen tutar için kredi verilecek."),
            ("A", "Thank you for resolving this quickly.", "Bu sorunu hızlı çözmüş olduğunuz için teşekkür ederim."),
            ("B", "Is there anything else I can help with?", "Başka bir konuda yardımcı olabilir miyim?"),
        ]),
    ],
    "yemek": [
        make_lines(1, [
            ("A", "The farm-to-table movement is gaining momentum.", "Çiftlikten masaya hareketi güç kazanıyor."),
            ("B", "More people care about where their food comes from.", "Daha fazla insan yemeklerinin nereden geldiğiyle ilgileniyor."),
            ("A", "Local produce is fresher and supports the community.", "Yerel ürünler daha taze ve topluluğu destekliyor."),
            ("B", "It's usually more expensive though.", "Genellikle daha pahalı."),
            ("A", "But you're paying for quality and sustainability.", "Ancak kalite ve sürdürülebilirlik için ödüyorsun."),
            ("B", "Do all your suppliers use organic methods?", "Tüm tedarikçileriniz organik yöntemleri kullanıyor mu?"),
            ("A", "Most, but not all. We're working on it.", "Çoğu, ama hepsi değil. Çalışıyoruz."),
            ("B", "Transparency is important to customers.", "Müşteriler için şeffaf olmalı."),
        ]),
        make_lines(2, [
            ("A", "I'd like to speak with the chef about the menu.", "Şefle menü hakkında konuşmak istiyorum."),
            ("B", "What would you like to discuss?", "Ne hakkında konuşmak istiyorsunuz?"),
            ("A", "We're hosting a dinner for guests with allergies.", "Alerjili misafirler için bir akşam yemeği düzenliyoruz."),
            ("B", "What specific allergies do we need to accommodate?", "Hangi belirli alerjileri göz önünde bulundurmamız gerekiyor?"),
            ("A", "Gluten, nuts, and shellfish.", "Gluten, fındık ve kabuklu deniz ürünleri."),
            ("B", "The chef can create a special tasting menu.", "Şef özel bir degüstasyon menüsü oluşturabilir."),
            ("A", "That would be perfect. When can we meet?", "Harika olur. Ne zaman buluşabiliriz?"),
            ("B", "How about tomorrow at 3 p.m.?", "Yarın saat 3'te nasıl olur?"),
        ]),
        make_lines(3, [
            ("A", "The service charge wasn't included in the bill.", "Servis ücreti hesaba dahil edilmemişti."),
            ("B", "Let me check the receipt for you.", "Fişinizi kontrol edeyim."),
            ("A", "It should be 15% for parties of six or more.", "Altı kişi ve üzeri gruplar için %15 olmalı."),
            ("B", "You're right, it was accidentally omitted.", "Haklısınız, tahakkak unutulmuştu."),
            ("A", "I don't want to pay it if it wasn't disclosed.", "Açıkça belirtilememişse ödemem istemiyorum."),
            ("B", "I'll waive it this time as a goodwill gesture.", "Bu kez iyilik niyetle düşüreceğim."),
            ("A", "Thank you, I appreciate that.", "Teşekkür ederim, takdir ediyorum."),
            ("B", "We value your patronage.", "Müşteri olduğunuz için değerli."),
        ]),
        make_lines(4, [
            ("A", "The new vegan menu options are impressive.", "Yeni vegan menü seçenekleri etkileyici."),
            ("B", "Have you tried the cashew cheesecake?", "Anacığzu cheesecake'ını denedin mi?"),
            ("A", "Not yet. Is it any good?", "Henüz. İyi mi?"),
            ("B", "It's surprisingly creamy and delicious.", "Şaşırtıcı derecede kremalı ve lezzetli."),
            ("A", "What's it made from?", "Nesinden yapılmış?"),
            ("B", "Cashews, coconut milk, and dates.", "Anacığ, süt ve hurma."),
            ("A", "I'll have a slice, please.", "Bir dilim alırım, lütfen."),
            ("B", "Excellent choice. It's our bestseller.", "Harika seçim. En çok satan ürünümüz."),
        ]),
    ],
    "ulasim": [
        make_lines(1, [
            ("A", "The congestion pricing plan is controversial.", "Tıklama ücreti planı tartışmalı."),
            ("B", "Drivers will have to pay to enter the city center.", "Sürücüler şehir merkezine girmek için ödeme yapacak."),
            ("A", "The goal is to reduce traffic and pollution.", "Hedef trafiği ve kirliliği azaltmak."),
            ("B", "But it unfairly targets low-income commuters.", "Ancak düşük gelirli yolcuları hedef alıyor."),
            ("A", "Public transit needs to be improved first.", "Önce toplu taşıma iyileştirilmeli."),
            ("B", "Agreed. Otherwise it's just another tax.", "Katıyorum. Aksi halde sadece bir vergidir."),
            ("A", "The revenue should fund transit improvements.", "Gelir toplu taşıma iyileştirmelerini finanse etmeli."),
            ("B", "That would make it more acceptable.", "Onu daha kabul edilebilir kılar."),
        ]),
        make_lines(2, [
            ("A", "I'm considering buying an electric car.", "Elektrikli bir araç almayı düşünüyorum."),
            ("B", "What's holding you back?", "Neden çekiniyorsun?"),
            ("A", "The charging infrastructure isn't reliable enough.", "Şarj altyapısı yeterince güvenilir değil."),
            ("B", "More charging stations are being built.", "Daha fazla şarj istasyonu inşa ediliyor."),
            ("A", "But long trips still require planning.", "Ancak uzun seyahatler hala planlama gerektiriyor."),
            ("B", "That will improve as adoption increases.", "Kabul artıkça iyileşecek."),
            ("A", "The environmental benefits are clear.", "Çevresel faydalar açık."),
            ("B", "Take one for a test drive this weekend.", "Hafta sonu bir sürüş testi yap."),
        ]),
        make_lines(3, [
            ("A", "The bike-share program is expanding to new neighborhoods.", "Bisiklet paylaşım programı yeni mahallelere genişliyor."),
            ("B", "Where will the new stations be located?", "Yeni istasyonlar nerede olacak?"),
            ("A", "Near universities and transit hubs.", "Üniversiteler ve ulaşım merkezleri yakınında."),
            ("B", "That makes them more accessible.", "Onları daha erişilebilir kılar."),
            ("A", "I hope they add more e-bikes too.", "Daha fazla elektrikli bisiklet eklemesini umuyorum."),
            ("B", "The app shows real-time bike availability.", "Uygulama anlık bisiklet müsaitliğini gösterir."),
            ("A", "I've started using it for short trips.", "Kısa seyahatler için kullanmaya başladım."),
            ("B", "It's convenient and good exercise.", "Pratik ve iyi bir egzersiz."),
        ]),
        make_lines(4, [
            ("A", "High-speed rail between cities is long overdue.", "Şehirler arası yüksek hızlı demiryolu uzun zamandır gerekiyordu."),
            ("B", "It would reduce short-haul flights significantly.", "Kısa mesafelek uçanları önemli ölçüde azaltır."),
            ("A", "The environmental impact would be positive.", "Çevresel olumlu etki olacaktı."),
            ("B", "But the construction costs are enormous.", "Ancak inşaat maliyetleri huge."),
            ("A", "It's an investment in the future.", "Gelecek için bir yatırımlar."),
            ("B", "Many countries have already implemented it.", "Birçok ülke zaten uyguladı."),
            ("A", "We shouldn't fall behind.", "Geri kalmamalıyız."),
            ("B", "Political will is the missing piece.", "Siyasi意志 eksik parça."),
        ]),
    ],
    "gunluk": [
        make_lines(1, [
            ("A", "I'm considering downsizing to a smaller home.", "Daha küçük bir eve taşınmayı düşünüyorum."),
            ("B", "What prompted this decision?", "Bu kararı ne etkiledi?"),
            ("A", "The kids have moved out and the house is too big.", "Çocuklar ayrıya çıkıp ev çok büyük."),
            ("B", "A smaller place would be easier to maintain.", "Daha küçük bir yer bakımı daha kolay."),
            ("A", "I'm worried about letting go of memories.", "Anıları bırakmaktan korkuyorum."),
            ("B", "You can keep what matters most.", "En önemli şeyleri tutabilirsin."),
            ("A", "Where would you recommend looking?", "Nerede aramayı önerirsin?"),
            ("B", "Something close to public transit and shops.", "Toplu taşıma ve mağazalara yakın bir şey."),
        ]),
        make_lines(2, [
            ("A", "I've been volunteering at the animal shelter.", "Haybar volontör olarak çalışıyorum."),
            ("B", "How did you get involved?", "Nasıl dahil oldun?"),
            ("A", "A friend invited me to help with the dogs.", "Bir arkadaş köpeklerle yardıma çağırdı."),
            ("B", "Do you enjoy it?", "Keyif alıyor musun?"),
            ("A", "It's rewarding but emotionally draining.", "Ödüllendirici ama duygusal olarak yorucu."),
            ("B", "Seeing animals find homes is worth it.", "Hayvanların ev bulmasını görmek değer."),
            ("A", "I'm thinking of adopting one myself.", "Kendi birini sahiplenmeyi düşünüyorum."),
            ("B", "That's a big commitment. Are you ready?", "Büyük bir sorumluluk. Hazır mısın?"),
        ]),
        make_lines(3, [
            ("A", "I'm planning to take a sabbatical next year.", "Yıl sonra bir sarıf yılı almayı planlıyorum."),
            ("B", "How long will you be away?", "Ne kadar süre uzaklaşacaksın?"),
            ("A", "Three months to travel and recharge.", "Üç ay seyahat ve dinlenmek için."),
            ("B", "Can you afford to take unpaid leave?", "Ücretsiz izin alabilir misin?"),
            ("A", "I've been saving for this for years.", "Bunun için yıllardır para biriktiriyorum."),
            ("B", "Where do you want to go?", "Nereye gitmek istiyorsun?"),
            ("A", "Southeast Asia, starting with Thailand.", "Güney Doğu Asya, Tayland'dan başlayarak."),
            ("B", "That sounds like an incredible adventure.", "İnanılmaz bir macera gibi görünüyor."),
        ]),
        make_lines(4, [
            ("A", "The neighborhood watch program is working well.", "Mahalle güvenlik programı iyi çalışıyor."),
            ("B", "Have there been fewer incidents?", "Daha az olay oldu mu?"),
            ("A", "Yes, break-ins have dropped significantly.", "Evet, hırslıklar önemli ölçüde düştü."),
            ("B", "More residents are participating now.", "Daha fazla sakin katılımıyor."),
            ("A", "The monthly meetings help build community.", "Aylık toplantılar topluluğu oluşturur."),
            ("B", "Knowing your neighbors makes a difference.", "Komşularını bilmek bir fark yaratıyor."),
            ("A", "I feel safer walking at night now.", "Artık gece yürürken daha güvenli hissediyorum."),
            ("B", "It's a collective effort.", "Kollektif bir çaba."),
        ]),
    ],
    "sohbet": [
        make_lines(1, [
            ("A", "I've been thinking about career change lately.", "Son zamanlarda meslek değişikliği hakkında düşünüyorum."),
            ("B", "What's motivating you to change?", "Değişiklik yapmak için neyle motive oldun?"),
            ("A", "I feel stuck in my current role.", "Mevcut rolümde takıldığımı hissediyorum."),
            ("B", "Have you explored other options?", "Diğer seçenekleri keşfettin mi?"),
            ("A", "I'm interested in user experience design.", "Kullanıcı deneyimi tasarımında ilgileniyorum."),
            ("B", "That's a growing field with good prospects.", "Büyüyen bir alan ve iyi fırsatları var."),
            ("A", "I'm taking an online course to learn the basics.", "Temelleri öğrenmek için çevrimiçi bir kurs alıyorum."),
            ("B", "Good idea. Networking will also help.", "İyi bir fikir. Networking de yardımcı olur."),
        ]),
        make_lines(2, [
            ("A", "Do you believe in work-life balance?", "İş-yaşam dengeye inanıyor musun?"),
            ("B", "Absolutely. It's essential for well-being.", "Emin olmak. Refah için gerekli."),
            ("A", "But many jobs demand constant availability.", "Ancak birçok iş sürekli erişilebilirlik talep ediyor."),
            ("B", "Setting boundaries is important.", "Sınırlar koymak önemli."),
            ("A", "I try not to check emails after 7 p.m.", "7'den sonra e-posta kontrol etmeye çalışmıyorum."),
            ("B", "That's a healthy habit.", "Sağlıklı bir alışkanlık."),
            ("A", "It took time to train my colleagues.", "Meslektaşlarımı eğitmek zaman aldı."),
            ("B", "Consistency is key.", "Tutarlılık anahtar."),
        ]),
        make_lines(3, [
            ("A", "I'm reading about artificial intelligence ethics.", "Yapay zeka etik hakkında okuyorum."),
            ("B", "What concerns you most about AI?", "AI konusunda en çok endişe verici ne?"),
            ("A", "Job displacement and algorithmic bias.", "İş kaybı ve algoritmik önyargı."),
            ("B", "Regulation hasn't caught up with the technology.", "Düzenleme teknolojiyi yakalayamadı."),
            ("A", "We need ethical frameworks for AI development.", "AI geliştirme için etik çerçevelere ihtiyacımız var."),
            ("B", "Who should be responsible for that?", "Bunun sorumlusu kim olmalı?"),
            ("A", "Governments, companies, and researchers together.", "Hükümetler, şirketler ve araştırmacılar birlikte."),
            ("B", "It's a complex issue with no easy answers.", "Karşılaşık bir konu ve kolay yanıt yok."),
        ]),
        make_lines(4, [
            ("A", "I've started practicing mindfulness meditation.", "Farkındalık meditasyonu pratiğe başladım."),
            ("B", "Has it helped with stress?", "Stresle yardımcı oldu mu?"),
            ("A", "Yes, I'm more present and less reactive.", "Evet, daha var oluyorum ve daha az tepki veriyorum."),
            ("B", "How often do you practice?", "Ne sıklıkla pratik yapıyorsun?"),
            ("A", "Twenty minutes every morning.", "Her sabah yirmi dakika."),
            ("B", "Consistency makes all the difference.", "Tutarlılık her şeyi değiştiriyor."),
            ("A", "I'd recommend it to anyone.", "Herkese öneririm."),
            ("B", "Maybe I'll join you sometime.", "Belki bir zamanlar sizinle katılıyım."),
        ]),
    ],
    "restoran": [
        make_lines(1, [
            ("A", "The tasting menu was a culinary journey.", "Degüstasyon menüsü bir gastronomi yolculuğu."),
            ("B", "Which course was your favorite?", "Hangi aşama favoriniz?"),
            ("A", "The seared scallops with cauliflower purée.", "Karnardaki midyeler lahanasız püresiyle."),
            ("B", "I loved the wagyu beef course.", "Wagyu dana et aşımasını çok sevdim."),
            ("A", "The wine pairings were excellent too.", "Şarap eşleştirmeleri de harika."),
            ("B", "The sommelier really knew their stuff.", "Şarapçı gerçekten işini biliyordu."),
            ("A", "It was worth every penny.", "Her parası değer."),
            ("B", "We should come back for the seasonal menu.", "Mevsimlik menü için geri dönmeliyiz."),
        ]),
        make_lines(2, [
            ("A", "I have a reservation under the name Martinez.", "Martinez adında bir rezervasyonum var."),
            ("B", "Let me check... yes, table for two at eight.", "Bakayım... evet, sekizde iki kişi için masa."),
            ("A", "We're celebrating an anniversary.", "Bir yıldönümünü kutluyoruz."),
            ("B", "Would you like a window table?", "Pencere masası ister misiniz?"),
            ("A", "Yes, that would be lovely.", "Evet, harika olur."),
            ("B", "I've noted it on your reservation.", "Rezervasyonunuza not ettim."),
            ("A", "Thank you for the special touch.", "Özel dokunuşunuz için teşekkür ederim."),
            ("B", "Enjoy your evening.", "İyi akşamlar dilerim."),
        ]),
        make_lines(3, [
            ("A", "The steak is cooked beyond what I ordered.", "Biftek siparişimin ötesinde pişmiş."),
            ("B", "I apologize. Would you like it replaced?", "Özür dilerim. Değiştirilsin mi?"),
            ("A", "Yes, medium-rare this time.", "Evet, bu sefer orta az pişmiş."),
            ("B", "It will be ready in about ten minutes.", "Yaklaşık on dakika içinde hazır olacak."),
            ("A", "Can I get a complimentary drink while waiting?", "Beklerken ücretsiz bir içecek alabilir miyim?"),
            ("B", "Of course. What would you like?", "Tabii. Ne istersiniz?"),
            ("A", "A glass of sparkling water, please.", "Bir bardak gazlı su, lütfen."),
            ("B", "Coming right up.", "Hemen getiriyorum."),
        ]),
        make_lines(4, [
            ("A", "I'd like to provide feedback about last night.", "Gece gece hakkında geri bildirim vermek istiyorum."),
            ("B", "We welcome all feedback, positive or negative.", "Olumlu veya olumsuz tüm geri bildirimleri karşılıyoruz."),
            ("A", "The ambiance was lovely but the noise level was high.", "Atmosfer harika ama gürültü seviyesi yüksek."),
            ("B", "We've had similar comments from other guests.", "Diğer misafirlerden benzer yorumlar aldık."),
            ("A", "It made conversation difficult.", "Söyleşi zorlaştırdı."),
            ("B", "We're looking into sound-dampening solutions.", "Gürültü giderme çözümlerine bakıyoruz."),
            ("A", "Thank you for taking it seriously.", "Ciddiye aldığınız için teşekkür ederim."),
            ("B", "Your input helps us improve.", "Geri bildiriminiz iyileştirmemize yardımcı olur."),
        ]),
    ],
    "otel": [
        make_lines(1, [
            ("A", "I'd like to inquire about your conference facilities.", "Konferans tesisleriniz hakkında bilgi almak istiyorum."),
            ("B", "How many attendees do you expect?", "Kaç katilımcı bekliyorsunuz?"),
            ("A", "About fifty people for a full-day seminar.", "Yaklaşık elli kişi bir günlük seminer için."),
            ("B", "We have a ballroom that can accommodate up to one hundred.", "Yüz kişiye kadar konaklayabilecek bir salonumuz var."),
            ("A", "Do you provide audiovisual equipment?", "Görsel ve işitsiz ekipman sağlıyor musunuz?"),
            ("B", "Yes, it's included with the room rental.", "Evet, odaların kiralamasıyla birlikte dahil."),
            ("A", "What about catering options?", "Catering seçenekleri nedir?"),
            ("B", "We offer several menu packages for different budgets.", "Farklı bütçeler için birkaç menü paketi sunuyoruz."),
        ]),
        make_lines(2, [
            ("A", "I need to dispute a charge on my bill.", "Hesabımda bir ücreti itiraz etmek istiyorum."),
            ("B", "Which charge are you referring to?", "Hangi ücreti kastınız?"),
            ("A", "The minibar charge from last night.", "Gece gecenin minibar ücreti."),
            ("B", "Let me check the records for your room.", "Odanız için kayıtlara bakayım."),
            ("A", "The timestamps don't match when I was in the room.", "Zaman damgaları odamda olduğum zamanla eşleşmiyor."),
            ("B", "You're right. I'll remove the charge immediately.", "Haklısınız. Hemen ücreti kaldırıyorum."),
            ("A", "Thank you for resolving this.", "Sorunu çözdüğünüz için teşekkür ederim."),
            ("B", "Is there anything else on the bill you'd like to discuss?", "Faturada başka bir şey tartışmak ister misiniz?"),
        ]),
        make_lines(3, [
            ("A", "I'd like to extend my stay by three more days.", "Konaklamamı üç gün daha uzatmak istiyorum."),
            ("B", "Let me check room availability for those dates.", "Bu tarihler için oda müsakranını kontrol edeyim."),
            ("A", "I need to stay through next Sunday.", "Gelecek Pazar gününe kadar kalmam gerekiyor."),
            ("B", "Good news - we can extend your reservation.", "İyi haber - rezervasyonunuzu uzatabiliriz."),
            ("A", "Will the rate remain the same?", "Fiyat aynı kalacak mı?"),
            ("B", "Yes, we'll honor your original rate.", "Evet, orijinal fiyatınızı koruyacağız."),
            ("A", "Great, please go ahead with the extension.", "Harika, lütfen uzatmayı gerçekleştirin."),
            ("B", "Done. Your new checkout is next Sunday.", "Tamam. Yeni çıkış tarihiniz gelecek Pazar."),
        ]),
        make_lines(4, [
            ("A", "I left my charger in the room after checkout.", "Çikiş sonrası şarj cihazımı odada unuttum."),
            ("B", "Let me check with housekeeping.", "Temizlik departmanıyla kontrol edeyim."),
            ("A", "It's a white laptop charger.", "Beyaz bir dizüstü bilgisayar şarj cihazı."),
            ("B", "Yes, we found it in room 412.", "Evet, 412 numaralı odada bulduk."),
            ("A", "Can I pick it up tomorrow?", "Yarın alabilir miyim?"),
            ("B", "Yes, just ask for it at the front desk.", "Evet, resepsyondan istemeniz yeterli."),
            ("A", "Thank you for your help.", "Yardımınız için teşekkür ederim."),
            ("B", "You're welcome. Have a safe trip.", "Rica ederim. İyi yolculuklar dilerim."),
        ]),
    ],
}

inserted = 0
for slug, dialogues in C1.items():
    scenario_id = scenario_ids[slug]
    for dialogue_group in dialogues:
        for dialogue_no, speaker, cefr, en, tr, line_order in dialogue_group:
            cur.execute(
                "INSERT INTO dialogue_lines (scenario_id, dialogue_no, speaker, cefr, en, tr, line_order) VALUES (?, ?, ?, 'c1', ?, ?, ?)",
                (scenario_id, dialogue_no, speaker, en, tr, line_order),
            )
            inserted += 1

conn.commit()

print()
print("=== C1 Senaryo bazli durum ===")
total = 0
for slug, scenario_id in scenario_ids.items():
    count = cur.execute("SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'c1'", (scenario_id,)).fetchone()[0]
    groups = cur.execute("SELECT COUNT(DISTINCT dialogue_no) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'c1'", (scenario_id,)).fetchone()[0]
    total += count
    print(f"  {slug} (id={scenario_id}): {count} C1 cumle, {groups} diyalog grubu")

print(f"\nToplam C1 cumle: {total} (8 senaryo x 4 diyalog x 8 cumle = 256)")
print(f"Eklenen satir: {inserted}")

conn.close()