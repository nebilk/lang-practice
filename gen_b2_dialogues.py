import sqlite3

conn = sqlite3.connect("data/lang-practice.db")
cur = conn.cursor()

deleted = cur.execute("DELETE FROM dialogue_lines WHERE cefr = 'b2'").rowcount
print(f"Silinen B2 satir: {deleted}")

scenario_ids = {}
for row in cur.execute("SELECT id, slug FROM dialogue_scenarios ORDER BY sort_order"):
    scenario_ids[row[1]] = row[0]

def make_lines(dialogue_no, lines):
    result = []
    for i, (speaker, en, tr) in enumerate(lines, 1):
        result.append((dialogue_no, speaker, 'b2', en, tr, i))
    return result

B2 = {
    "sokak": [
        make_lines(1, [
            ("A", "I've been living in this neighborhood for five years.", "Bu mahalledede beş yıldır yaşıyorum."),
            ("B", "How has the area changed since you moved here?", "Buraya taşınınca böyle bölge nasıl değişti?"),
            ("A", "It's become much more vibrant with new cafes and shops.", "Yeni kafelere ve dükkanlara çok daha canlı hale geldi."),
            ("B", "Do you feel safe walking around at night?", "Gece yerlerde yürürken güvenli hissediyor musun?"),
            ("A", "Generally yes, though some streets are poorly lit.", "Genelde evet, ancak bazı sokaklar yeterli aydınlatmalı değil."),
            ("B", "The city council should install more streetlights.", "Belediye daha fazla sokak lambası takmalı."),
            ("A", "I agree. Safety should be a priority.", "Katıyorum. Güvenlik bir öncelik olmalı."),
            ("B", "Let's attend the neighborhood meeting next week.", "Haftaya mahalle toplantısına gitmekle beraber."),
        ]),
        make_lines(2, [
            ("A", "Could you help me find the post office?", "Postanenin yerini bulmamı yardımcı olabilir misiniz?"),
            ("B", "It's just around the corner, past the bakery.", "Fırından sonra hemen köşede."),
            ("A", "Is it open on Saturdays?", "Cumartesi günleri açık mı?"),
            ("B", "Yes, but it closes earlier than on weekdays.", "Evet, ancak hafta içinden daha erken kapanıyor."),
            ("A", "I need to send a package overseas.", "Yurtdışına bir paket göndermem gerekiyor."),
            ("B", "You'll need to fill out a customs form.", "Bir gümrük beyannamesi doldurmanız gerekecek."),
            ("A", "Do you know the shipping rates?", "Kargo fiyatlarını biliyor musunuz?"),
            ("B", "It depends on the weight and destination.", "Ağırlık ve varış yerine bağlı."),
        ]),
        make_lines(3, [
            ("A", "I'm looking for a reliable plumber.", "Güvenilir bir terzi arıyorum."),
            ("B", "Why do you need a plumber?", "Neden bir terze ihtiyacın var?"),
            ("A", "There's a leak under my kitchen sink.", "Mutfak wastaşımdan sızıntı var."),
            ("B", "I can recommend someone who fixed mine last month.", "Geçtiğim ay benimki tamir eden birini önerebilirim."),
            ("A", "How much did they charge?", "Ne kadar ücret istedi?"),
            ("B", "It was reasonable, about eighty dollars for the job.", "Maliyet uygunかった, iş için yaklaşık sekiz yüz dolar."),
            ("A", "Can I have their contact number?", "İletişim numarasını alabilir miyim?"),
            ("B", "Sure, I'll text it to you right now.", "Tabii, hemen size mesaj atıyorum."),
        ]),
        make_lines(4, [
            ("A", "The new bicycle lane on Main Street is great.", "Ana Caddede yeni bisiklet yolu harika."),
            ("B", "I agree, but not everyone follows the rules.", "Katıyorum, ancak herkes kurallara uymuyor."),
            ("A", "Some drivers still park in the bike lane.", "Bazı sürücüler hala bisiklet yolunda park ediyor."),
            ("B", "They should be fined for that.", "Buna karşı ceza kesilmeli."),
            ("A", "The city needs to enforce the regulations more strictly.", "Şehir düzenlemeleri daha katı uygulamalı."),
            ("B", "More cyclists would use it if it felt safer.", "Daha güvenli hissettirse daha fazla bisikletçi kullanırdı."),
            ("A", "I ride to work every day now.", "Artık her gün işe bisikletle gidiyorum."),
            ("B", "That's wonderful for your health and the environment.", "Sağlığınız ve çevre için harika."),
        ]),
    ],
    "is": [
        make_lines(1, [
            ("A", "I'd like to discuss my performance review.", "Performans değerlendirmesi hakkında konuşmak istiyorum."),
            ("B", "Of course. Come in and have a seat.", "Tabii. İçeri gelip oturun."),
            ("A", "I feel I've exceeded my targets this quarter.", "Bu çeyrek期间 hedeflerimi aşmış olduğumu hissediyorum."),
            ("B", "Your sales numbers are impressive, I agree.", "Satış rakamlarınız etkileyici, katılıyorum."),
            ("A", "I'd like to request a salary adjustment.", "Maaş düzenleme talep etmek istiyorum."),
            ("B", "Let's discuss that after reviewing your goals.", "Hedeflerinizi gözden geçirdikten sonra tartışalım."),
            ("A", "When can we schedule that meeting?", "Bu toplantıyı ne zaman planlayabiliriz?"),
            ("B", "How about next Tuesday afternoon?", "Salı öğleden sonra nasıl olur?"),
        ]),
        make_lines(2, [
            ("A", "The project deadline has been moved up.", "Proje teslim tarihi ertelendi."),
            ("B", "When is the new deadline?", "Yeni teslim tarihi ne zaman?"),
            ("A", "It's now two weeks earlier than planned.", "Planlanan tarihden iki hafta daha erken."),
            ("B", "That's going to be challenging for the team.", "Takım için zorlayıcı olacak."),
            ("A", "We may need to bring in additional resources.", "Ek kaynaklara ihtiyacımız olabilir."),
            ("B", "I'll speak with management about freelancers.", "Freelancerlar konusunda yönetimle konuşacağım."),
            ("A", "Thank you for supporting us.", "Bize destek verdiğiniz için teşekkür ederim."),
            ("B", "We'll make it work somehow.", "Nasıl olsa halledeceğiz."),
        ]),
        make_lines(3, [
            ("A", "I need to request remote work for two days.", "İki gün uzaktan çalışma izni almak istiyorum."),
            ("B", "What's the reason for the request?", "Talep nedeni nedir?"),
            ("A", "I have to wait for a delivery at home.", "Evde bir teslimat beklemem gerekiyor."),
            ("B", "Is your work suitable for remote setup?", "İşiniz uzaktan çalışmaya uygun mu?"),
            ("A", "Yes, I can attend all meetings online.", "Evet, tüm toplantılara online katılabilirim."),
            ("B", "Alright, I'll approve it for Thursday and Friday.", "Tamam, Perşembe ve Cuma için onaylıyorum."),
            ("A", "Thank you, I appreciate your flexibility.", "Teşekkür ederim, esnekliğiniz için."),
            ("B", "Just make sure you're reachable by phone.", "Sadece telefonla erişilebilir olduğunuzdan emin olun."),
        ]),
        make_lines(4, [
            ("A", "I'm resigning from my position next month.", "Ay sonundan itibaren istifa edeceğim."),
            ("B", "I'm sorry to hear that. May I ask why?", "Bunu duymak üzücü. Nedenini sorabilir miyim?"),
            ("A", "I've received an offer I can't refuse.", "Reddedemeyeceğim bir teklif aldım."),
            ("B", "How much notice are you giving?", "Kaç haftalık bildirimde bulunuyorsunuz?"),
            ("A", "The standard four weeks, as per my contract.", "Sözleşmeme göre standart dört hafta."),
            ("B", "We'll need to start looking for your replacement.", "Sizin yerinize başvuru yapmaya başlamamız gerekecek."),
            ("A", "I'll help train the new person before I leave.", "Ayrılmadan önce yeni kişiyi eğitmeye yardımcı olurum."),
            ("B", "Thank you for your professionalism.", "Profesyonellikleriniz için teşekkür ederim."),
        ]),
    ],
    "yemek": [
        make_lines(1, [
            ("A", "I'd like to make a reservation for Saturday night.", "Cumartesi gece için bir rezervasyon yapmak istiyorum."),
            ("B", "What time and how many people?", "Hangi saatte ve kaç kişi için?"),
            ("A", "Eight o'clock for two people.", "Sekizde iki kişi için."),
            ("B", "Do you have a preference for indoor or outdoor seating?", "İçeride mi yoksa dışarıda mı oturmak istersiniz?"),
            ("A", "We'd prefer the patio if it's available.", "Teras mevcutsa tercih ederiz."),
            ("B", "I can book that for you. Any special requests?", "Bunu sizin için rezerve edebilirim. Özel bir istek var mı?"),
            ("A", "We're celebrating an anniversary.", "Bir yıldönümünü kutluyoruz."),
            ("B", "We'll arrange a complimentary dessert for you.", "Sizin için ücretsiz bir tatlı düzenleyeceğiz."),
        ]),
        make_lines(2, [
            ("A", "I have a severe nut allergy. Is this dish safe?", "Ciddi bir fındık alerjim var. Bu yemek güvenli mi?"),
            ("B", "Let me check with the kitchen immediately.", "Hemen mutfakla kontrol edeyim."),
            ("A", "It's important, even trace amounts can cause a reaction.", "Önemli, hatta miktar bile bir tepki gerektirebilir."),
            ("B", "The chef confirms there are no nuts in this recipe.", "Şef bu tarifte fındık olmadığını onayladı."),
            ("A", "Is it prepared in a separate area?", "Ayırılan bir bölümde hazırlanıyor mu?"),
            ("B", "Yes, we take allergies very seriously here.", "Evet, burada alerjiler ciddiye alınıyor."),
            ("A", "Thank you for being so careful.", "Bu kadar dikkatli olduğunuz için teşekkür ederim."),
            ("B", "Your safety is our priority.", "Güvenliğiniz bizim önceliğimizdir."),
        ]),
        make_lines(3, [
            ("A", "The food took over an hour to arrive.", "Yemek gelmesi saat bir gözü etti."),
            ("B", "I'm very sorry for the delay.", "Gecikme için çok özür dilerim."),
            ("A", "We were hungry and the kids were getting restless.", "Açtık ve çocuklar kıvranmaya başladı."),
            ("B", "May I offer you a complimentary appetizer?", "Ücretsiz bir başlangıç yemeği sunabilir miyim?"),
            ("A", "That would be nice, thank you.", "İyi olur, teşekkür ederim."),
            ("B", "I'll also speak with the manager about this.", "Bu konuda müdürle de konuşacağım."),
            ("A", "I hope it doesn't happen again.", "Yeniden olmasını umuyorum."),
            ("B", "We'll do our best to improve.", "İyileştirmek için elimizden gelenin yapacağız."),
        ]),
        make_lines(4, [
            ("A", "Is there a vegetarian tasting menu?", "Vejetaryen bir degüstasyon menüsü var mı?"),
            ("B", "Yes, we offer a five-course vegetarian menu.", "Evet, beş konsomiçli bir vejetaryen menümüz var."),
            ("A", "Does it include any dairy or eggs?", "Süt veya yumurta içeriyor mu?"),
            ("B", "Some dishes do, but we can make them vegan.", "Bazı yemekler içerir, ancak vegan yapabiliriz."),
            ("A", "I'd like the vegan version, please.", "Vegan versiyonunu isterim, lütfen."),
            ("B", "Excellent choice. Would you like wine pairing?", "Harika seçim. Şarap eşleştirmesi ister misiniz?"),
            ("A", "Yes, please recommend something light.", "Evet, hafif bir şey önerebilir misiniz?"),
            ("B", "A crisp white wine would pair well.", "Bir taze beyaz şarap iyi eşleşir."),
        ]),
    ],
    "ulasim": [
        make_lines(1, [
            ("A", "I missed my train. When is the next one?", "Trenimi kaçırdım. Sonraki olan ne zaman?"),
            ("B", "The next train departs in twenty minutes.", "Sonraki tren yirmi dakikada kalkıyor."),
            ("A", "Is it on Platform 3?", "3. peronda mı?"),
            ("B", "Yes, follow the signs to Platform 3.", "Evet, 3. peron 쪽으로 işaretleri takip edin."),
            ("A", "Can I use the same ticket?", "Aynı bileti kullanabilir miyim?"),
            ("B", "Yes, it's valid for the whole day.", "Evet, gün boyunca geçerlidir."),
            ("A", "Thank you for your help.", "Yardımınız için teşekkür ederim."),
            ("B", "No problem. Have a safe trip.", "Sorun değil. İyi yolculuklar dilerim."),
        ]),
        make_lines(2, [
            ("A", "I'd like to report a lost item on the bus.", "Otobüste bir şeyi kaybettimi bildirmek istiyorum."),
            ("B", "What did you lose and when?", "Neyi ve ne zaman kaybettiniz?"),
            ("A", "I left my umbrella on seat 12 this morning.", "Bugün sabah 12 numaralı koltuğa şemsiyemi unuttum."),
            ("B", "We'll check with the driver and get back to you.", "Sürücüyle kontrol edip size geri döneceğiz."),
            ("A", "Can I pick it up at the terminal?", "Terminalde alabilir miyim?"),
            ("B", "Yes, bring your ID to verify ownership.", "Evet, mülkiyetinizi doğrulamak için kimliğinizi getirin."),
            ("A", "What are the office hours?", "Ofis saatleri nedir?"),
            ("B", "We're open from 8 a.m. to 6 p.m., Monday to Friday.", "Pazartesi ile Cuma arasında saat sekizden altıya kadar açıkız."),
        ]),
        make_lines(3, [
            ("A", "Is there a direct bus to the airport?", "Havaalanına giden direkt otobüs var mı?"),
            ("B", "Yes, the express bus leaves every thirty minutes.", "Evet, expres otobüs her otuz dakikada bir kalkıyor."),
            ("A", "Where does it depart from?", "Nerden kalkıyor?"),
            ("B", "From the central bus station on Platform B.", "Merkez otobüs istasyonunun B peronundan."),
            ("A", "How long is the journey?", "Sefer ne kadar sürebilir?"),
            ("B", "About forty-five minutes, depending on traffic.", "Trafiğe bağlı olarak yaklaşık kırk beş dakika."),
            ("A", "Can I buy the ticket on the bus?", "Bileti otobüste alabilir miyim?"),
            ("B", "Yes, the driver accepts contactless payment.", "Evet, sürücü temasuz ödemeyi kabul ediyor."),
        ]),
        make_lines(4, [
            ("A", "The subway was delayed again today.", "Metro bugün tekrar geç kalmış."),
            ("B", "It seems to happen every day lately.", "Son zamanlarda her gün olduğu gibi görünüyor."),
            ("A", "I was late for an important meeting.", "Önemli bir toplantıya geç kaldım."),
            ("B", "Have you considered cycling instead?", "Bunun yerine bisikletten bahsetmiştiniz mi?"),
            ("A", "The route isn't bike-friendly unfortunately.", "Malesef rota bisiklet dostu değil."),
            ("B", "The city is working on new bike lanes.", "Şehir yeni bisiklet yolları üzerinde çalışıyor."),
            ("A", "I hope they finish them soon.", "Hemen bitirmesini umuyorum."),
            ("B", "So do I. It would help a lot of commuters.", "Bende öyle. Çok sayıda yolcu için büyük yardımcı olur."),
        ]),
    ],
    "gunluk": [
        make_lines(1, [
            ("A", "I've been feeling stressed lately.", "Son zamanlarda stresli hissediyorum."),
            ("B", "What's been causing the stress?", "Stresin nedeni nedir?"),
            ("A", "Work deadlines and family responsibilities.", "İş teslim tarihleri ve aile sorumlulukları."),
            ("B", "Have you tried any relaxation techniques?", "Rahatlatma teknikleri denediniz mi?"),
            ("A", "I've started meditating for ten minutes a day.", "Günde on dakika meditasyon yapmaya başladım."),
            ("B", "That's a great start. How is it going?", "Harika bir başlangıç. Nasıl gidiyor?"),
            ("A", "It's helping, but I still feel overwhelmed sometimes.", "Yardımcı oluyor, ama bazen hala işaretleyemem."),
            ("B", "Don't be too hard on yourself. Take it one day at a time.", "Kendinize çok sert davramayın. Birer gün birer gün ilerleyin."),
        ]),
        make_lines(2, [
            ("A", "I'm thinking of starting a vegetable garden.", "Sebze bahçesi başlatmayı düşünüyorum."),
            ("B", "That's wonderful! Do you have enough space?", "Harika! Yeterli alanınız var mı?"),
            ("A", "Yes, my backyard gets plenty of sunlight.", "Evet, avluma plenty güneş ışığı alıyor."),
            ("B", "What vegetables do you want to grow?", "Hangisini yetiştirmek istiyorsun?"),
            ("A", "Tomatoes, peppers, and lettuce to start.", "İlk olarak domates, biber ve marul."),
            ("B", "You'll need good soil and regular watering.", "İyi toprağa ve düzenli sulamaya ihtiyacınız olacak."),
            ("A", "Can you recommend a good gardening book?", "İyi bir bahçe kitapı önerebilir misiniz?"),
            ("B", "I'll lend you my favorite one.", "En sevdiğimi ödünç veririm."),
        ]),
        make_lines(3, [
            ("A", "I need to renew my driver's license.", "Sürücü belkimizi yenilemem gerekiyor."),
            ("B", "Have you made an appointment online?", "Online randevu aldınız mı?"),
            ("A", "Not yet. Is it required?", "Henüz. Zorunlu mu?"),
            ("B", "Yes, walk-ins aren't accepted anymore.", "Evet, artık direkt gidilemiyor."),
            ("A", "What documents do I need to bring?", "Hangi belgeleri getirmem gerekiyor?"),
            ("B", "Your current license, ID, and a photo.", "Mevcut belgenizi, kimliğinizi ve bir fotoğrafı."),
            ("A", "Is there a vision test?", "Görme testi var mı?"),
            ("B", "Yes, it's part of the renewal process.", "Evet, yenileme işleminin bir parçasıdır."),
        ]),
        make_lines(4, [
            ("A", "I'm organizing a neighborhood cleanup day.", "Mahalle temizleme günü düzenliyorum."),
            ("B", "That's a great initiative. When is it?", "Harika bir girişim. Ne zaman?"),
            ("A", "Next Saturday morning at nine.", "Gelecek Cumartesi sabahı dokuzda."),
            ("B", "I'd like to volunteer. What should I bring?", "Gönüllü olmak isterim. Ne getirmeliyim?"),
            ("A", "Just bring gloves and comfortable shoes.", "Sadece eldiven ve rahat ayakkabı getirin."),
            ("B", "Will there be trash bags provided?", "Çöp poşetleri sağlanacak mı?"),
            ("A", "Yes, we'll have everything at the meeting point.", "Evet, buluşma noktasında her şey olacak."),
            ("B", "Count me in. I'll bring a friend too.", "Ben de dahil olurum. Bir arkadaşı da getireceğim."),
        ]),
    ],
    "sohbet": [
        make_lines(1, [
            ("A", "Have you ever thought about learning a new language?", "Yeni bir dil öğrenmeyi düşündünüz mü?"),
            ("B", "Yes, I've been considering Spanish for a while.", "Evet, bir süredir İspanyolca düşünüyorum."),
            ("A", "Why Spanish? Do you plan to travel?", "Neden İspanyolca? Seyahat planlıyor musunuz?"),
            ("B", "I want to volunteer in South America next year.", "Gelecek yıl Güney Amerika'da gönüllü olmak istiyorum."),
            ("A", "That's amazing! Which country?", "Harika! Hangisi?"),
            ("B", "Probably Colombia or Peru.", "Muhtemelen Kolombiya veya Peru."),
            ("A", "I can help you practice if you'd like.", "İsterseniz pratik yapmanıza yardımcı olabilirim."),
            ("B", "Really? That would be so helpful.", "Gerçekten? Çok yardımcı olur."),
        ]),
        make_lines(2, [
            ("A", "I'm reading an interesting book about psychology.", "Psikoloji hakkında ilginç bir kitap okuyorum."),
            ("B", "What's it about? What's the title?", "Ne hakkında? Adı nedir?"),
            ("A", "It's about how habits shape our daily lives.", "Alışkanlıkların günlük hayatimızı nasıl şekillendirdiği hakkında."),
            ("B", "That sounds useful. Can I borrow it when you're done?", "İşe yarar gibi görünüyor. Bittiğinizde ödünç alabilir miyim?"),
            ("A", "Of course, just let me know when.", "Tabii, ne zaman istediğinizi söyleyin."),
            ("B", "Do you think small changes really make a difference?", "Küçük değişikliklerin gerçekten bir fark yarattığını düşünüyor musun?"),
            ("A", "Yes, the author explains it with scientific evidence.", "Evet, yazar bilimsel kanıtlarla açıklıyor."),
            ("B", "I'd love to hear more about it.", "Daha fazlasını duymak isterim."),
        ]),
        make_lines(3, [
            ("A", "What's your favorite way to relax after work?", "İştan sonra rahatlamak için ne yapmayı seviyorsun?"),
            ("B", "I usually go for a run in the park.", "Genelde parkoğlunda koşuşa çıkarım."),
            ("A", "Running helps clear your mind too, right?", "Koşu zihni de rahatlatır, değil mi?"),
            ("B", "Yes, it's my daily therapy.", "Evet, günlük terapi."),
            ("A", "I prefer taking a long bath with music.", "Ben müzikle uzun bir banyo almayı tercih ederim."),
            ("B", "That sounds very relaxing.", "Çok rahatlatıcı görünüyor."),
            ("A", "Would you like to join me for a run sometime?", "Bazı zaman koşuşuma katılmak ister misin?"),
            ("B", "Sure, Saturday morning works for me.", "Tabii, Cumartesi sabahı benim için uygun."),
        ]),
        make_lines(4, [
            ("A", "I'm planning a trip to Japan next spring.", "İlkbahar Japonya'ya bir yolculuk planlıyorum."),
            ("B", "That's exciting! How long will you stay?", "Harika! Ne kadar sürecek?"),
            ("A", "About two weeks. I want to see Tokyo and Kyoto.", "Yaklaşık iki hafta. Tokyo ve Kyoto'yu görmek istiyorum."),
            ("B", "Have you learned any Japanese phrases?", "Japonca kelime öğrendiniz mi?"),
            ("A", "Just basic greetings and thank you.", "Sadece temel selam ve teşekkür kelimeleri."),
            ("B", "You should learn how to order food too.", "Yemek siparişi vermenin de öğrenmeli."),
            ("A", "Good idea. Do you know any good apps?", "İyi bir fikir. İyi bir uygulama biliyor musun?"),
            ("B", "I recommend Duolingo for beginners.", "Başlangıç için Duolingo önerebilirim."),
        ]),
    ],
    "restoran": [
        make_lines(1, [
            ("A", "I'd like to make a reservation for a business dinner.", "İş akşamı yemeği için bir rezervasyon yapmak istiyorum."),
            ("B", "What date and time would you prefer?", "Hangi tarihi ve saati tercih edersiniz?"),
            ("A", "Friday at seven-thirty for four people.", "Cuma saat yedey buçuk dört kişi için."),
            ("B", "Do you need a private room or a quiet table?", "Özel bir odaya mı yoksa sessize bir masaya mı ihtiyacınız var?"),
            ("A", "A quiet corner table would be ideal.", "Sessiz bir köşe masası ideal olur."),
            ("B", "I can arrange that. Any dietary restrictions?", "Bunu düzenleyebilirim. Bir diyet kısıtlaması var mı?"),
            ("A", "One guest is gluten-free.", "Bir misafir gluten işlememeli."),
            ("B", "We have several gluten-free options on the menu.", "Menümüzde birkaç gluten-siz seçenek var."),
        ]),
        make_lines(2, [
            ("A", "The service was slow tonight.", "Gece servis yavaş oldu."),
            ("B", "I apologize for the inconvenience.", "Oluşan rahatsızlık için özür dilerim."),
            ("A", "We waited forty minutes for our main course.", "Ana yemeğimiz için kırk dakika bekledik."),
            ("B", "The kitchen was short-staffed today.", "Mutfak bugün kadro yetersizliği yaşadı."),
            ("A", "I understand, but it affected our experience.", "Anlıyorum, ancak deneyimimizi etkiledi."),
            ("B", "May I offer you complimentary coffee and dessert?", "Ücretsiz kahve ve tatlı sunabilir miyim?"),
            ("A", "That's a fair gesture. Thank you.", "Makul bir hareket. Teşekkür ederim."),
            ("B", "We'll make sure it doesn't happen again.", "Yeniden olmamaya dikkat edeceğiz."),
        ]),
        make_lines(3, [
            ("A", "Can you recommend a good wine with fish?", "Balık ile iyi eşleşen bir şarap önerebilir misiniz?"),
            ("B", "A crisp white wine like Sauvignon Blanc would pair well.", "Sauvignon Blanc gibi taze bir beyaz şarap iyi eşleşir."),
            ("A", "Do you have that by the glass?", "Bunu bardağa mı alabiliriz?"),
            ("B", "Yes, it's fourteen dollars per glass.", "Evet, bardağa on dört dolar."),
            ("A", "I'll take a glass, please.", "Bir bardak alırım, lütfen."),
            ("B", "Would you like to see the full wine list first?", "Önce tam şarap listesini görmek ister misiniz?"),
            ("A", "No, this is fine. Thank you.", "Hayır, bu yeterli. Teşekkür ederim."),
            ("B", "I'll bring it right away.", "Hemen getiriyorum."),
        ]),
        make_lines(4, [
            ("A", "I'm hosting a dinner party next weekend.", "Hafta sonuna bir akşam yemeği’organisation edeceğim."),
            ("B", "Do you need catering or just takeout?", "Catering mi mi sadece paketleme mi istersiniz?"),
            ("A", "I'd like catering for about fifteen guests.", "Yaklaşık on beş misafir için catering isterim."),
            ("B", "What type of cuisine are you thinking of?", "Hangisini düşünüyorsunuz?"),
            ("A", "Mediterranean with vegetarian options.", "Akdeniz mutfağı, vejetaryen seçenekler ile."),
            ("B", "I can send you a sample menu and pricing.", "Örnek bir menü ve fiyat gönderebilirim."),
            ("A", "Please include delivery and setup.", "Lütfen teslimatı ve kurulumu dahil edin."),
            ("B", "Certainly. I'll email it to you by tomorrow.", "Tabii. Yarına kadar size e-posta atarım."),
        ]),
    ],
    "otel": [
        make_lines(1, [
            ("A", "I'd like to upgrade my room to a suite.", "Odamı sütilere yükseltmek istiyorum."),
            ("B", "Let me check availability for your dates.", "Tarihleriniz için müsakranı kontrol edeyim."),
            ("A", "I'm staying until next Thursday.", "Gelecek Perşembe'ye kadar kalıyorum."),
            ("B", "We have a junior suite available for an additional eighty dollars per night.", "Ekstra gecede seksen dolar için bir junior süitimiz var."),
            ("A", "Is breakfast included with the suite?", "Süitle kahvaltı dahil mi?"),
            ("B", "Yes, suite guests enjoy complimentary breakfast.", "Evet, süit konukları ücretsiz kahvaltı benefitlerinden yararlanır."),
            ("A", "I'll take it. Can you upgrade me now?", "Alırım. Şimdi yükseltebilir misiniz?"),
            ("B", "Certainly. Your new room is ready now.", "Tabii. Yeni odanız hazır."),
        ]),
        make_lines(2, [
            ("A", "I'd like to request a late checkout at 2 p.m.", "Öğleden sonra saat ikide geç çikiş talep etmek istiyorum."),
            ("B", "Let me check if that's possible.", "Mümkün olup olmadığını kontrol edeyim."),
            ("A", "My flight doesn't leave until evening.", "Uçuşum akşamya kadar kalkmıyor."),
            ("B", "Yes, we can arrange a late checkout for you.", "Evet, size için geç bir çikiş düzenleyebiliriz."),
            ("A", "Is there an extra charge for this?", "Buna ek bir ücret var mı?"),
            ("B", "There's a twenty-dollar fee for late checkout.", "Geç çikiş için yirmi dolar ücret var."),
            ("A", "That's acceptable. Please proceed.", "Kabul edilebilir. Lütfen devam edin."),
            ("B", "Done. Enjoy your remaining time at the hotel.", "Tamam. Otelde kalan zamanınızı keyifle geçirin."),
        ]),
        make_lines(3, [
            ("A", "I need to store my luggage after checkout.", "Çikiş sonrası bagajımı saklamam gerekiyor."),
            ("B", "Of course. Our baggage room is available until 6 p.m.", "Tabii. Bagaj odamız saat altıya kadar kullanılabilir."),
            ("A", "Is it secure? Can I leave it unattended?", "Güvenli mi? İzlenmeden bırakabilir miyim?"),
            ("B", "Yes, it's monitored by security cameras and staff.", "Evet, güvenlik kameraları ve personel tarafından izlenmektedir."),
            ("A", "I'll be back by four to pick it up.", "Dört é kadar geri dönerim."),
            ("B", "Just show your claim ticket at the desk.", "Sadece masada talonunuzu gösterin."),
            ("A", "Thank you for the assistance.", "Yardımınız için teşekkür ederim."),
            ("B", "You're welcome. Have a safe journey home.", "Rica ederim. Eve iyi bir yolculuk dilerim."),
        ]),
        make_lines(4, [
            ("A", "There's a problem with the hot water in my room.", "Odamda sıcak suyla ilgili bir sorun var."),
            ("B", "I'm sorry to hear that. I'll send maintenance right away.", "Bunu duyduğum için özür dilerim. Hemen bakım ekibini göndereceğim."),
            ("A", "It's been cold since this morning.", "Bugün sabahından beri soğuk."),
            ("B", "Our technician will check the boiler within twenty minutes.", "Teknisyenimiz yirmi dakika içinde kazanla ilgilenecek."),
            ("A", "Can I use the gym showers in the meantime?", "Araya spor salonu duşlarını kullanabilir miyim?"),
            ("B", "Of course, they're available 24 hours.", "Tabii, 24 saat erişilebilir."),
            ("A", "Thank you. I'll head there now.", "Teşekkürler. Şimdi oraya gitceğim."),
            ("B", "We'll fix this as soon as possible.", "Bunu en kısa sürede düzelticez."),
        ]),
    ],
}

inserted = 0
for slug, dialogues in B2.items():
    scenario_id = scenario_ids[slug]
    for dialogue_group in dialogues:
        for dialogue_no, speaker, cefr, en, tr, line_order in dialogue_group:
            cur.execute(
                "INSERT INTO dialogue_lines (scenario_id, dialogue_no, speaker, cefr, en, tr, line_order) VALUES (?, ?, ?, 'b2', ?, ?, ?)",
                (scenario_id, dialogue_no, speaker, en, tr, line_order),
            )
            inserted += 1

conn.commit()

print()
print("=== B2 Senaryo bazli durum ===")
total = 0
for slug, scenario_id in scenario_ids.items():
    count = cur.execute("SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'b2'", (scenario_id,)).fetchone()[0]
    groups = cur.execute("SELECT COUNT(DISTINCT dialogue_no) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'b2'", (scenario_id,)).fetchone()[0]
    total += count
    print(f"  {slug} (id={scenario_id}): {count} B2 cumle, {groups} diyalog grubu")

print(f"\nToplam B2 cumle: {total} (8 senaryo x 4 diyalog x 8 cumle = 256)")
print(f"Eklenen satir: {inserted}")

conn.close()