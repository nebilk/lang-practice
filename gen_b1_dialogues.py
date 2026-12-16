import sqlite3

conn = sqlite3.connect("data/lang-practice.db")
cur = conn.cursor()

deleted = cur.execute("DELETE FROM dialogue_lines WHERE cefr = 'b1'").rowcount
print(f"Silinen B1 satir: {deleted}")

scenario_ids = {}
for row in cur.execute("SELECT id, slug FROM dialogue_scenarios ORDER BY sort_order"):
    scenario_ids[row[1]] = row[0]

def make_lines(dialogue_no, lines):
    result = []
    for i, (speaker, en, tr) in enumerate(lines, 1):
        result.append((dialogue_no, speaker, 'b1', en, tr, i))
    return result

B1 = {
    "sokak": [
        make_lines(1, [
            ("A", "Excuse me, where is the nearest pharmacy?", "Affedersiniz, en yakin eczane nerede?"),
            ("B", "Go straight, then turn left at the traffic light.", "Duz gidin, sonra trafik isiginda sola donun."),
            ("A", "Is it far from here?", "Buradan uzak mi?"),
            ("B", "No, just a five-minute walk.", "Hayir, sadece bes dakikalik bir mesafe."),
            ("A", "Thank you so much for your help.", "Cok tesekkur ederim, yardiminiz icin."),
            ("B", "You're welcome. Have a nice day.", "Rica ederim. Iyi gunler dilerim."),
            ("A", "Do you know if it's open now?", "Su an acik mi oldugunu biliyor musunuz?"),
            ("B", "Yes, until eight o'clock tonight.", "Evet, gec akasma saat sekize kadar acik."),
        ]),
        make_lines(2, [
            ("A", "I'd like to report a lost wallet.", "Kaybettigim bir cuzdan bildirmek istiyorum."),
            ("B", "When and where did you lose it?", "Nerede ve ne zaman kaybettiniz?"),
            ("A", "Yesterday at the bus station, I think.", "Dun otobus istasyonunda, sanirim."),
            ("B", "Please fill out this form.", "Lutfen bu formu doldurun."),
            ("A", "Do I need to show my ID?", "Kimligimi gostermek zorunda muyum?"),
            ("B", "Yes, please bring your identity card.", "Evet, lutfen kimlik kartinizi getirin."),
            ("A", "Will you call me if someone finds it?", "Bulursa beni arar misiniz?"),
            ("B", "Of course, we'll contact you right away.", "Tabii, hemen sizinle irtibata gecicegiz."),
        ]),
        make_lines(3, [
            ("A", "Can I try on this jacket?", "Bu ceketten deneyebilir miyim?"),
            ("B", "Sure, the fitting room is over there.", "Tabii, giysime deneme odasi orada."),
            ("A", "Do you have this in a larger size?", "Bunu daha buyuk bedende var misiniz?"),
            ("B", "Let me check for you. Size XL getireyim mi?", "Bir kontrol edeyim. Size XL getireyim mi?"),
            ("A", "Yes, please. And what's the price?", "Evet, lutfen. Ve fiyati nedir?"),
            ("B", "It's seventy-five dollars.", "Yetmis bes dolardir."),
            ("A", "I'll take it. Can I pay by card?", "Alirim. Kartla odenebilir miyim?"),
            ("B", "Yes, we accept all major cards.", "Evet, tum ana kartlari kabul ediyoruz."),
        ]),
        make_lines(4, [
            ("A", "Could you recommend a good hotel?", "Iyi bir otel onerir misiniz?"),
            ("B", "It depends on your budget.", "Bune bagli. Bune gore degisir."),
            ("A", "Around one hundred dollars per night.", "Gecede yaklasik yuz dolar."),
            ("B", "I suggest the Grand Hotel in the city center.", "Sehir merkezindeki Grand Oteli oneririm."),
            ("A", "Is it close to the subway station?", "Metro istasyonuna yakin mi?"),
            ("B", "Yes, just two blocks away.", "Evet, sadece iki blok uzakta."),
            ("A", "Thank you. I'll book a room for two nights.", "Tesekkurler. Iki gece icin oda rezerve edecegim."),
            ("B", "You're welcome. Enjoy your stay.", "Rica ederim. Konaklamanizi keyiflice gecirin."),
        ]),
    ],
    "is": [
        make_lines(1, [
            ("A", "I'm writing to apply for the marketing position.", "Pazarlama pozisyonu icin basvuru yapiyorum."),
            ("B", "Do you have any relevant experience?", "Ilgili deneyiminiz var mi?"),
            ("A", "Yes, three years at a digital agency.", "Evet, bir dijital ajanstayim uclu yil."),
            ("B", "Can you start next month?", "Ay basinda baslayabilir misiniz?"),
            ("A", "Yes, I can give two weeks' notice.", "Evet, iki haftalik bildirimde bulunabilirim."),
            ("B", "Great. We'll send you the contract.", "Harika. Sozlesmenizi gonderecegiz."),
            ("A", "Thank you for the opportunity.", "Firsat icin tesekkur ederim."),
            ("B", "We'll be in touch soon.", "Yakin zamanda sizinle irtibata gecicegiz."),
        ]),
        make_lines(2, [
            ("A", "The meeting has been rescheduled to Friday.", "Toplantı Cuma'ya ertelenmistir."),
            ("B", "What time should we join?", "Kaca baslamaliyiz?"),
            ("A", "Ten a.m. in the conference room.", "Saat on, toplantı odasında."),
            ("B", "Do I need to prepare a presentation?", "Sunum hazirlamam gerekir mi?"),
            ("A", "Yes, please bring slides on the quarterly results.", "Evet, lutfen cevikli rapor slaytlarini getirin."),
            ("B", "Understood. I'll have them ready by Thursday.", "Anladim. Persembe'ye kadar hazirlayacagim."),
            ("A", "See you there.", "Orada gorusuruz."),
            ("B", "Thank you. Goodbye.", "Tesekkurler. Gorusuruz."),
        ]),
        make_lines(3, [
            ("A", "I need to request a day off next week.", "Hafta icinde bir izin almak istiyorum."),
            ("B", "Which day and what's the reason?", "Hangisi ve neden nedir?"),
            ("A", "Tuesday, for a family appointment.", "Sali, aile randevusu icin."),
            ("B", "Let me check the team calendar.", "Bir kontrol edeyim. Takim takvinine bir bakayim."),
            ("A", "Is it okay if I work from home that day?", "O gun evden calismak durumunda muyum / izin alabilir miyim?"),
            ("B", "Yes, that's fine. Just let me know by Monday.", "Evet, sorun degil. Pazartesiye kadar bildirin."),
            ("A", "Thank you, I appreciate it.", "Tesekkur ederim, takdir ederim."),
            ("B", "No problem. Enjoy your day off.", "Sorun degil. Iz gununuzu keyiflice gecirin."),
        ]),
        make_lines(4, [
            ("A", "Could you explain this invoice to me?", "Bu faturayi aciklayabilir misiniz?"),
            ("B", "Of course. Which part is unclear?", "Tabii. Hangi kisim net degil?"),
            ("A", "The charges for extra services.", "Ek hizmet icin olan ucretler."),
            ("B", "Those are for the premium support package.", "O, premium destek paketine aittir."),
            ("A", "I didn't sign up for that.", "Buna kayit olmamistim."),
            ("B", "I'll remove the charge and send a new invoice.", "Ucreti kaldirip yeni bir fatura gonderecegim."),
            ("A", "Thank you for fixing this.", "Bunu düzeltmistiginiz icin tesekkur ederim."),
            ("B", "You're welcome. Let me know if you need anything else.", "Rica ederim. Baska bir seye ihtiyaciniz olursa soyleyin."),
        ]),
    ],
    "yemek": [
        make_lines(1, [
            ("A", "Could I see the dessert menu, please?", "Tatli menüsünü görebilir miyim?"),
            ("B", "Certainly. Here you are.", "Elbette. Buyurun."),
            ("A", "What do you recommend?", "Neyi onerirsiniz?"),
            ("B", "The chocolate fondant is very popular.", "Cikolatalı fondant çok popüler."),
            ("A", "Is it served with ice cream?", "Dondurma ile mi servis edilir?"),
            ("B", "Yes, vanilla ice cream on the side.", "Evet, yanında vanilya dondurması."),
            ("A", "I'll have that, please.", "Bunu alırım, lütfen."),
            ("B", "Coming right up.", "Hemen getiriyorum."),
        ]),
        make_lines(2, [
            ("A", "Is this dish vegetarian?", "Bu yemek vegeteriyen mi?"),
            ("B", "Yes, it contains no meat or fish.", "Evet, et veya balık içermiyor."),
            ("A", "Does it have any dairy products?", "Süt ürünü içeriyor mu?"),
            ("B", "It has cheese and cream.", "Peynir ve krema içeriyor."),
            ("A", "I'm allergic to dairy. Is there an alternative?", "Süt ürünlerine alerjim var. Alternatif var mı?"),
            ("B", "We can make it without cheese.", "Peynirsiz yapabiliriz."),
            ("A", "Great, please do that.", "Harika, lütfen öyle yapın."),
            ("B", "It'll be ready in ten minutes.", "On dakikada hazır olur."),
        ]),
        make_lines(3, [
            ("A", "Can we split the bill?", "Hesabı bölebilir miyiz?"),
            ("B", "Of course. How would you like to split it?", "Tabii. Nasıl bölmek istersiniz?"),
            ("A", "Half each, please.", "İkimize eşit bölün, lütfen."),
            ("B", "Would you like to pay by card or cash?", "Kartla mı yoksa nakitle mi ödemek istersiniz?"),
            ("A", "I'll pay by card.", "Ben kartla öderim."),
            ("B", "Please insert your card into the terminal.", "Lütfen kartınızı terminöre takın."),
            ("A", "Here's my PIN.", "Şifrem buyurun."),
            ("B", "Thank you. Here are your receipts.", "Teşekkürler. Buyurun fişleriniz."),
        ]),
        make_lines(4, [
            ("A", "This soup is too salty for me.", "Bu çorba benim için çok tuzlu."),
            ("B", "I'm sorry about that. Let me take it back.", "Özür dilerim. Geri alayım."),
            ("A", "Could you make a less salty one?", "Daha az tuzlu bir tane yapabilir misiniz?"),
            ("B", "Of course, it'll be ready in five minutes.", "Elbette, beş dakikada hazır olur."),
            ("A", "Thank you. And can I get some bread?", "Teşekkür ederim. Ekmek alabilir miyim?"),
            ("B", "Sure, fresh bread coming right up.", "Tabii, taze ekmek geliyor."),
            ("A", "Much appreciated.", "Çok teşekkür ederim."),
            ("B", "Enjoy your meal.", "Afiyet olsun."),
        ]),
    ],
    "ulasim": [
        make_lines(1, [
            ("A", "Does this train stop at Central Station?", "Bu tren Zentral İstasyon'da durur mu?"),
            ("B", "Yes, it's the next stop after City Hall.", "Evet, Beşhirye'den sonraki durağ."),
            ("A", "How long until we arrive?", "Varışa ne kadar süre var?"),
            ("B", "About fifteen minutes.", "Yaklaşık on beş dakika."),
            ("A", "Is there a dining car on this train?", "Bu trende yemek vagonu var mı?"),
            ("B", "Yes, in carriage number five.", "Evet, beş numaralı vagonda."),
            ("A", "Thank you for the information.", "Bilgi için teşekkür ederim."),
            ("B", "You're welcome. Have a safe journey.", "Rica ederim. İyi yolculuklar."),
        ]),
        make_lines(2, [
            ("A", "I'd like to rent a car for three days.", "Üç gün için araç kiralamak istiyorum."),
            ("B", "What type of car are you looking for?", "Hangisini arıyorsunuz?"),
            ("A", "Something compact and fuel-efficient.", "Kompakt ve yakıt tasarruflu bir şey."),
            ("B", "We have a hybrid available for forty dollars a day.", "Günde kırk dolarlık bir hibritimiz var."),
            ("A", "That sounds good. Do you take credit cards?", "İyi görünüyor. Kredi kartı kabul ediyor musunuz?"),
            ("B", "Yes, we accept Visa and MasterCard.", "Evet, Visa ve MasterCard kabul ediyoruz."),
            ("A", "I'll take it. Can I pick it up tomorrow?", "Alırım. Yarın alabilir miyim?"),
            ("B", "Sure, we open at eight a.m.", "Tabii, saat sekizde açarız."),
        ]),
        make_lines(3, [
            ("A", "Where can I buy a monthly pass?", "Aylık bileti nereden alabilirim?"),
            ("B", "At the ticket office or through the app.", "Bilet ofisinden veya uygulamadan."),
            ("A", "Does it cover buses and the subway?", "Otobüs ve metroyu kapsıyor mu?"),
            ("B", "Yes, all public transportation in the city.", "Evet, şehirdeki tüm toplu taşıma araçları."),
            ("A", "How much does it cost?", "Ne kadar?"),
            ("B", "Sixty dollars for unlimited rides.", "Sınırsız sefer için altmış dolar."),
            ("A", "I'll take one, please.", "Bir tane alırım, lütfen."),
            ("B", "Here's your pass. Tap it on the reader.", "Buyurun aboneliğiniz. Okuyucuya sürükleyin."),
        ]),
        make_lines(4, [
            ("A", "Is there a delay on the red line?", "Kırmızı hatta gecikme var mı?"),
            ("B", "Yes, due to a signal problem.", "Evet, bir sinyal sorunundan dolayı."),
            ("A", "How long is the delay?", "Gecikme ne kadar sürecek?"),
            ("B", "Approximately twenty minutes.", "Yaklaşık yirmi dakika."),
            ("A", "Should I take a different route?", "Başka bir rota almalı mıyım?"),
            ("B", "You could take the green line instead.", "Yeşil hattı tercih edebilirsiniz."),
            ("A", "Thank you for letting me know.", "Bilgilendirdiğiniz için teşekkür ederim."),
            ("B", "No problem. Sorry for the inconvenience.", "Sorun değil. Özür dileriz."),
        ]),
    ],
    "gunluk": [
        make_lines(1, [
            ("A", "I'm planning to move to a new apartment.", "Yeni bir daireye taşınmayı planlıyorum."),
            ("B", "When are you planning to move?", "Ne zaman taşınmayı planlıyorsun?"),
            ("A", "At the end of next month.", "Ay sonuna doğru."),
            ("B", "Do you need help with packing?", "Paketleme konusunda yardıma ihtiyacın var mı?"),
            ("A", "Yes, that would be really helpful.", "Evet, çok yardımcı olur."),
            ("B", "I'm free this weekend. Can I come over?", "Bu hafta sonu musaitim. Gelip kommebilir miyim?"),
            ("A", "Sure, Saturday morning works for me.", "Tabii, Cumartesi sabahı uygun."),
            ("B", "Great, I'll bring some boxes too.", "Harika, ben de birkaç kutu getiririm."),
        ]),
        make_lines(2, [
            ("A", "Have you seen my keys anywhere?", "Anahtarlarımı nerede gördün mü?"),
            ("B", "Did you check the kitchen counter?", "Mutfak masasını kontrol ettin mi?"),
            ("A", "Yes, they're not there.", "Evet, orada değil."),
            ("B", "Maybe they're in your coat pocket.", "Belki palto cebinde."),
            ("A", "Let me check... No, not there either.", "Bakayım... Hayır, orada da değil."),
            ("B", "Did you leave them in the car?", "Arabada mı unuttun?"),
            ("A", "Oh, you're right! They're in the car.", "Ah, haklısın! Arabada."),
            ("B", "Glad I could help.", "Yardımcı olabildiğime sevindim."),
        ]),
        make_lines(3, [
            ("A", "What time does the library close?", "Kütüphane kaçta kapanıyor?"),
            ("B", "It closes at eight p.m. on weekdays.", "Hafta içi saat sekizde kapanıyor."),
            ("A", "What about weekends?", "Hafta sonu ne zaman?"),
            ("B", "On Saturdays it's open until five.", "Cumartesi saat beşe kadar açık."),
            ("A", "And it's closed on Sundays?", "Pazar günü kapalı mı?"),
            ("B", "Yes, completely closed on Sundays.", "Evet, pazar günü tamamen kapalı."),
            ("A", "Thanks. I'll go there after work.", "Teşekkürler. İşten sonra oraya gideceğim."),
            ("B", "Don't forget your student ID.", "Öğrenci kimliğini unutma."),
        ]),
        make_lines(4, [
            ("A", "I'm thinking of adopting a dog.", "Bir köpek sahiplenmeyi düşünüyorum."),
            ("B", "That's a big responsibility. Do you have time?", "Büyük bir sorumluluk. Zamanın var mı?"),
            ("A", "I work from home three days a week.", "Haftada üç gün evden çalışıyorum."),
            ("B", "That helps. Which breed are you considering?", "Bu iyi. Hangisini düşünüyorsun?"),
            ("A", "Maybe a golden retriever. They're friendly.", "Belki bir golden retriever. Dost canlısı."),
            ("B", "They need a lot of exercise.", "Çok egzersize ihtiyacı var."),
            ("A", "I can take it for walks every morning.", "Her sabah yürüyüşe götürebilirim."),
            ("B", "Good luck with your new pet.", "Yeni evcil hayvanınla başarılar dilerim."),
        ]),
    ],
    "sohbet": [
        make_lines(1, [
            ("A", "Have you traveled abroad before?", "Yabancı bir ülkeye gitmiş misin?"),
            ("B", "Yes, I went to Italy last summer.", "Evet, geç yaz İtalya'ya gittim."),
            ("A", "How was it? How long did you stay?", "Nasıldı? Ne kadar kaldın?"),
            ("B", "It was amazing. I stayed for two weeks.", "Harikaydi. İki hafta kaldım."),
            ("A", "Which cities did you visit?", "Hangileri şehre gittin?"),
            ("B", "Rome, Florence, and Venice.", "Roma, Floransa ve Venedik."),
            ("A", "Did you try the authentic pizza?", "Gerçek pizza'yı denedin mi?"),
            ("B", "Of course! It was delicious.", "Tabii! Çok lezzetliydi."),
        ]),
        make_lines(2, [
            ("A", "I'm learning to play the guitar.", "Gitar çalmayı öğreniyorum."),
            ("B", "That's cool! How long have you been learning?", "Harika! Ne kadar süredir öğreniyorsun?"),
            ("A", "For about three months now.", "Yaklaşık üç aydır."),
            ("B", "Can you play any songs yet?", "Henüz bir şarkı calabiliyor musun?"),
            ("A", "Just a few simple ones.", "Sadece birkaç basit şarkı."),
            ("B", "Would you like to play together sometime?", "Bazı zaman birlikte çalamayız mı?"),
            ("A", "Sure, that would be fun.", "Tabii, eğlenceli olur."),
            ("B", "Great, let me know when you're free.", "Harika, musait olduğunda söyle."),
        ]),
        make_lines(3, [
            ("A", "What do you usually do on weekends?", "Hafta sonları ne yapıyorsun genellikle?"),
            ("B", "I like to go hiking in the mountains.", "Dağlarda yürüyüşe çıkmayı severim."),
            ("A", "That sounds refreshing. Do you go alone?", "Bunolu yenileme gibi. Yalnız mı gidiyorsun?"),
            ("B", "Usually with a group of friends.", "Genellikle bir grup arkadaşla."),
            ("A", "I prefer relaxing at home with a book.", "Ben evde bir kitapla rahatlamayı tercih ederim."),
            ("B", "What kind of books do you read?", "Ne tür kitaplar okusun?"),
            ("A", "Mostly science fiction and history.", "Çoğunlukla bilim kurgu ve tarih."),
            ("B", "We should exchange book recommendations sometime.", "Bazı zaman kitap önerileri alışveriş edelim."),
        ]),
        make_lines(4, [
            ("A", "Did you watch the game last night?", "Dün gece maçı izledin mi?"),
            ("B", "Yes, it was an exciting match.", "Evet, heyecan verici bir maçtı."),
            ("A", "Who scored the winning goal?", "Kazanan golü kim attı?"),
            ("B", "The captain scored in the last minute.", "Kaptan son dakikada attı."),
            ("A", "I missed it. I was working late.", "Farketdim. Geceye kadar çalışıyordum."),
            ("B", "I can send you the highlights.", "Özetini gönderebilirim."),
            ("A", "That would be great, thanks.", "Çok iyi olur, teşekkürler."),
            ("B", "No problem. I'll text you later.", "Sorun değil. Daha sonra mesaj atarım."),
        ]),
    ],
    "restoran": [
        make_lines(1, [
            ("A", "Do you have a table available for four?", "Dört kişi için boş masa var mı?"),
            ("B", "Yes, but there might be a short wait.", "Evet, ancak kısa bir bekleme olabilir."),
            ("A", "How long is the wait?", "Bekleme ne kadar sürecek?"),
            ("B", "About ten minutes. Would you like to wait at the bar?", "Yaklaşık on dakika. Barda beklemek ister misiniz?"),
            ("A", "Yes, can we order drinks while waiting?", "Evet, beklerken içecek sipariş edebilir miyiz?"),
            ("B", "Of course. What would you like?", "Tabii. Ne istersiniz?"),
            ("A", "Two glasses of white wine, please.", "İki bardağ Beyaz şarap, lütfen."),
            ("B", "Coming right up. We'll call you when your table is ready.", "Hemen getiriyorum. Masanız hazır olduğunda ararız."),
        ]),
        make_lines(2, [
            ("A", "What's the chef's special today?", "Bugünün şef özel yemeği nedir?"),
            ("B", "Grilled salmon with asparagus and lemon butter sauce.", "Izgara somon, hırsot ve limonlu tereyağlı sos."),
            ("A", "That sounds delicious. Is it spicy?", "Lezzetli görünüyor. Acı mı?"),
            ("B", "No, it's mild. You can add chili flakes if you like.", "Hayır, hafif. İster isen biber tozu ekleyebilirsiniz."),
            ("A", "I'll have that with a side of roasted potatoes.", "Bunu kızarmış patateslerle alırım."),
            ("B", "Excellent choice. Would you like an appetizer first?", "Mükemmel bir seçim. Önce bir meze ister misiniz?"),
            ("A", "Yes, the bruschetta, please.", "Evet, bruschetta, lütfen."),
            ("B", "Great, I'll put the order in right away.", "Harika, siparişi hemen veriyorum."),
        ]),
        make_lines(3, [
            ("A", "This steak is overcooked.", "Bu biftek fazla pişmiş."),
            ("B", "I'm sorry about that. Would you like me to replace it?", "Özür dilerim. Değiştireyim mi?"),
            ("A", "Yes, could you make it medium-rare this time?", "Evet, bu sefer orta az pişmiş olsun."),
            ("B", "Absolutely. It'll be out in ten minutes.", "Emin olabilirsiniz. On dakikada çıkar."),
            ("A", "Thank you. And can I get a glass of water?", "Teşekkürler. Bir bardak su alabilir miyim?"),
            ("B", "Of course. Still or sparkling?", "Tabii. Sade mi gazlı mı?"),
            ("A", "Sparkling, please.", "Gazlı, lütfen."),
            ("B", "Right away. I'll also bring a fresh steak.", "Hemen getiriyorum. Taze bir biftek de getiricem."),
        ]),
        make_lines(4, [
            ("A", "Can we see the wine list?", "Şarap listesini görebilir miyim?"),
            ("B", "Of course. Here you are.", "Tabii. Buyurun."),
            ("A", "Do you have a good red wine under thirty dollars?", "Otuz dolar altında iyi bir kırmızı şarap var mı?"),
            ("B", "Yes, this Malbec from Argentina is excellent.", "Evet, bu Arjantin Malbec'i harika."),
            ("A", "How much is it by the glass?", "Bardağının fiyatı nedir?"),
            ("B", "It's twelve dollars per glass.", "On iki dolar bardağa."),
            ("A", "I'll take a glass, please.", "Bir bardak alırım, lütfen."),
            ("B", "Great choice. I'll open it for you right away.", "Harika seçim. Hemen açarım."),
        ]),
    ],
    "otel": [
        make_lines(1, [
            ("A", "I'd like to check in, please.", "Check-in yapmak istiyorum."),
            ("B", "May I have your name and ID, please?", "İsminiz ve kimliğinizi alabilir miyim?"),
            ("A", "Sure. Here's my passport and confirmation.", "Tabii. Pasaportum ve onay belgesim buyurun."),
            ("B", "You have a deluxe king room for three nights.", "Üç gece için deluxe kral odanız var."),
            ("A", "Can I get a late checkout at noon?", "Öğle saatinde geç çikiş yapabilir miyim?"),
            ("B", "Let me check availability.", "Bir bakayım. Müsaitliği kontrol edeyim."),
            ("A", "Thank you. Also, is breakfast included?", "Teşekkür ederim. Ayrıca kahvaltı dahil mi?"),
            ("B", "Yes, breakfast is served from six to ten a.m.", "Evet, kahvaltı altı ile on arasindadir."),
        ]),
        make_lines(2, [
            ("A", "The air conditioning in my room isn't working.", "Odamdaki klima çalışmıyor."),
            ("B", "I'm sorry for the inconvenience. I'll send someone up.", "Rahatsızlık verdiğim için özür dilerim. Yukarı göndereceğim."),
            ("A", "Can you fix it today?", "Bugün düzeltir misiniz?"),
            ("B", "Our technician will be there within thirty minutes.", "Teknisyenimiz otuz dakika içinde orada olacak."),
            ("A", "Thank you. It's very hot in here.", "Teşekkür ederim. Burada çok sıcak."),
            ("B", "Would you like a fan in the meantime?", "Araya bir ventilatör ister misiniz?"),
            ("A", "Yes, please. That would help.", "Evet, lütfen. Yardımcı olur."),
            ("B", "I'll bring one right away.", "Hemen getiriyorum."),
        ]),
        make_lines(3, [
            ("A", "I'd like to extend my stay by two more nights.", "Konaklamamı iki gece daha uzatmak istiyorum."),
            ("B", "Let me check if the room is available.", "Odanın müsait olup olmadığına bakayım."),
            ("A", "I need it until Saturday.", "Cumartesi'ye kadar gerekiyor."),
            ("B", "Yes, we can extend your reservation.", "Rezervasyonunuzu uzatabiliriz."),
            ("A", "What's the additional cost?", "Ek ücret nedir?"),
            ("B", "It's one hundred and fifty dollars per night.", "Geceye yüzelli beş dolar."),
            ("A", "Okay, I'll take it.", "Tamam, alırım."),
            ("B", "Great. Your new checkout date is Saturday.", "Yeni çıkış tarihiniz Cumartesi."),
        ]),
        make_lines(4, [
            ("A", "I lost my room key. Can I get a new one?", "Oda anahtarımı kaybettim. Yeni bir tane alabilir miyim?"),
            ("B", "Of course. May I see your ID first?", "Tabii. Önce kimliğinizi görmeliyim."),
            ("A", "Sure. Here it is.", "Tabii. Buyurun."),
            ("B", "Here's your new key. Room number four zero five.", "Yeni anahtarınız buyurun. Dört zero beş numaralı oda."),
            ("A", "Thank you. Is there a charge for this?", "Teşekkürler. Bunun bir ücreti var mı?"),
            ("B", "No, replacement keys are complimentary for guests.", "Hayır, misafirler için ekstra anahtar ücretsizdir."),
            ("A", "Great, thanks a lot.", "Harika, çok teşekkür ederim."),
            ("B", "You're welcome. Have a pleasant stay.", "Rica ederim. Keyifli bir konaklama dilerim."),
        ]),
    ],
}

inserted = 0
for slug, dialogues in B1.items():
    scenario_id = scenario_ids[slug]
    for dialogue_group in dialogues:
        for dialogue_no, speaker, cefr, en, tr, line_order in dialogue_group:
            cur.execute(
                "INSERT INTO dialogue_lines (scenario_id, dialogue_no, speaker, cefr, en, tr, line_order) VALUES (?, ?, ?, 'b1', ?, ?, ?)",
                (scenario_id, dialogue_no, speaker, en, tr, line_order),
            )
            inserted += 1

conn.commit()

print()
print("=== B1 Senaryo bazli durum ===")
total = 0
for slug, scenario_id in scenario_ids.items():
    count = cur.execute("SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'b1'", (scenario_id,)).fetchone()[0]
    groups = cur.execute("SELECT COUNT(DISTINCT dialogue_no) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'b1'", (scenario_id,)).fetchone()[0]
    total += count
    print(f"  {slug} (id={scenario_id}): {count} B1 cumle, {groups} diyalog grubu")

print(f"\nToplam B1 cumle: {total} (8 senaryo x 4 diyalog x 8 cumle = 256)")
print(f"Eklenen satir: {inserted}")

conn.close()