import sqlite3

conn = sqlite3.connect("data/lang-practice.db")
cur = conn.cursor()

deleted = cur.execute("DELETE FROM dialogue_lines WHERE cefr = 'c2'").rowcount
print(f"Silinen C2 satir: {deleted}")

scenario_ids = {}
for row in cur.execute("SELECT id, slug FROM dialogue_scenarios ORDER BY sort_order"):
    scenario_ids[row[1]] = row[0]

def make_lines(dialogue_no, lines):
    result = []
    for i, (speaker, en, tr) in enumerate(lines, 1):
        result.append((dialogue_no, speaker, 'c2', en, tr, i))
    return result

C2 = {
    "sokak": [
        make_lines(1, [
            ("A", "The socioeconomic disparities in this city are striking.", "Şehirdeki sosyoekonomik farklılıklar dikkat çekici."),
            ("B", "Gentrification has displaced many long-term residents.", "Gentrifikasyon birçok uzun yıllı sakinini yerinden etmekle beraber."),
            ("A", "Public services are unevenly distributed across neighborhoods.", "Halk hizmetleri mahalleler arasında eşit dağılmamaktadır."),
            ("B", "Policy interventions are urgently needed to address this.", "Bunu gidermek için politik müdahaleler acilen gerekli."),
            ("A", "Community land trusts could help preserve affordable housing.", "Topluluk araçları, uygun fiyatlı konutu korumaya yardımcı olabilir."),
            ("B", "But political will remains the biggest obstacle.", "Ancak siyasi irade en büyük engel korumaktadır."),
            ("A", "Grassroots organizing is starting to gain traction.", "Yerel düzenlemeler başarı kazanmaya başlıyor."),
            ("B", "Sustained pressure will be necessary for real change.", "Gerçek değişim için sürekli basınç gereklidir."),
        ]),
        make_lines(2, [
            ("A", "Urban planning must prioritize pedestrian-friendly infrastructure.", "Kentsel planlama, yaya dostu altyapıyı öncelikli görmelidir."),
            ("B", "Cities designed around cars fail to serve their residents.", "Arabaya göre inşa edilmiş şehirler sakinlerine hizmet edemez."),
            ("A", "Mixed-use development can reduce the need for long commutes.", "Karışık kullanımlı geliştirme, uzun mesafeli yolculuk ihtiyacını azaltabilir."),
            ("B", "Zoning laws often prevent such integrated approaches.", "Bölgeleme kanunları genellikle bu tür entegre yaklaşımları engeller."),
            ("A", "Reforming those laws requires political courage.", "Bu kanunların reformu siyasi cesaret gerektirir."),
            ("B", "The long-term environmental benefits are substantial.", "Uzun vadeli çevresel faydalar büyük ölçüdedir."),
            ("A", "We need to think beyond election cycles.", "Seçim döngülerinin ötesine bakmamız gerekir."),
            ("B", "Future generations will judge us by our actions now.", "Gelecek nesiller, şimdiki eylemlerimizle bizi yargılayacaktır."),
        ]),
        make_lines(3, [
            ("A", "The protest remained peaceful throughout the afternoon.", "Tıktıklama protestosu öğleden sonra boyunca barışçalı kaldı."),
            ("B", "The police response was measured and proportionate.", "Polis yanıtı ölçülü ve uygun oranlılıkta idi."),
            ("A", "Media coverage often focuses on isolated incidents.", "Medya izolasyon etkinliklerine genellikle odaklanır."),
            ("B", "This can distort public perception of the movement.", "Bu, hareket hakkında halkın algısını bozabilir."),
            ("A", "Social media allows activists to bypass traditional gatekeepers.", "Sosyal medya, etkinlerin geleneksel kapı bekçilerini atlatmasına olanak tanır."),
            ("B", "But misinformation spreads just as quickly.", "Ancak yanlış bilgis de aynı hızda yayılır."),
            ("A", "Critical media literacy is essential in this environment.", "Bu ortamda eleştirel medya okur yazarlığı gerekli."),
            ("B", "Citizens must verify information before sharing it.", "Vatandaşlar bilgi paylaşmadan önce doğrulamalıdır."),
        ]),
        make_lines(4, [
            ("A", "Historic preservation and urban development often clash.", "Tarihi koruma ve kentsel gelişim genellikle çakışır."),
            ("B", "Demolishing old buildings erases cultural memory.", "Eski binaların yıkılması kültürel hafızayı siler."),
            ("A", "Adaptive reuse can honor the past while serving present needs.", "Uyarlanabilir yeniden kullanım, geçmişe saygı göstererken şu anki ihtiyaçlara hizmet edebilir."),
            ("B", "Developers often prioritize profit over preservation.", "Geliştiriciler genellikle koruma yerine karlılığı önler."),
            ("A", "Tax incentives could encourage preservation efforts.", "Vergi teşvikleri koruma çabalarını teşvik edebilir."),
            ("B", "Community input should shape these decisions.", "Bu tür kararları şekillendirmede topluluk görüşü olmalıdır."),
            ("A", "Once a landmark is lost, it's gone forever.", "Bir yer işareti kaybolursa, sonsuza kadar kaybolur."),
            ("B", "We owe it to future generations to protect our heritage.", "Mirasımızı korumak için gelecek nesillere borçluyuz."),
        ]),
    ],
    "is": [
        make_lines(1, [
            ("A", "The proposed merger raises significant antitrust concerns.", "Önerilen birleşme önemli çekişme endişeleri doğuruyor."),
            ("B", "Regulators will scrutinize market concentration closely.", "Düzenleyiciler market yoğunlaşmasını yakından inceleyecek."),
            ("A", "Consumer choice could be reduced in several regions.", "Tüketicilerin seçimi bazı bölgelerde kısıtlanabilir."),
            ("B", "The combined entity would control over 40% of the market.", "Birleşik varlık pazarın %40'sinden fazlasını kontrol edecek."),
            ("A", "Divestiture of certain assets may be required.", "Bazı varlıkların satılması gerekebilir."),
            ("B", "That could diminish the expected synergies.", "Bu, beklenmeyen sinergileri azaltabilir."),
            ("A", "Shareholders are eager for the deal to close.", "Hisse senedi sahipleri işlem capped olmasını istiyor."),
            ("B", "Due diligence will take several more months.", "Sorumluluk araştırması birkaç ay daha sürecek."),
        ]),
        make_lines(2, [
            ("A", "Remote work has fundamentally altered workplace dynamics.", "Uzaktan çalışma, çalışma yeri dinamiklerini köklü bir şekilde değiştirdi."),
            ("B", "Some employees thrive with flexibility, others feel isolated.", "Bazı çalışanlar esneklikte gelişir, diğerleri yalnızlık hissediyor."),
            ("A", "Company culture is harder to maintain virtually.", "Sanal ortamda şirket kültürünü sürdürmek daha zordur."),
            ("B", "Intentional efforts are needed to foster connection.", "Bağlantıyı teşvik etmek için amaca yönelik çabalar gerekli."),
            ("A", "Hybrid models may offer the best of both worlds.", "Karma modeller her ikisinin de iyi yanlarını sunabilir."),
            ("B", "Clear communication protocols are essential.", "Net iletişim protokolleri gerekli."),
            ("A", "Managers must be trained to lead distributed teams.", "Yöneticiler, dağıtılmış ekipleri liderlik etmek için eğitilmelidir."),
            ("B", "The future of work is still being written.", "Çalışmanın geleceği hâlâ yazılıyor."),
        ]),
        make_lines(3, [
            ("A", "The gig economy offers flexibility but lacks stability.", "Gig ekonomisi esneklik sunar ama istikrarsızdır."),
            ("B", "Workers often lack benefits and job security.", "Çalışanlar genellikle sosyal haklar ve iş güvencesine sahip değillerdir."),
            ("A", "Portable benefits could address this gap.", "Taşınabilir sosyal haklar bu boşluğu giderebilir."),
            ("B", "Classification as independent contractors is a key issue.", "Bağımsız merciler olarak sınıflandırılması önemli bir konudur."),
            ("A", "Regulatory frameworks haven't caught up with reality.", "Düzenleyici çerçeveler gerçekliği yakalayamadı."),
            ("B", "Policymakers must balance innovation with worker protection.", "Politikacıları, inovasyon ile çalışan koruması arasında denge kurmalıdır."),
            ("A", "Collective bargaining remains difficult for gig workers.", "Gig çalışanları için kolektif müzakere hala zordur."),
            ("B", "Platform algorithms exert significant control over workers.", "Platform algoritmaları çalışanlar üzerinde önemli denetime sahiptir."),
        ]),
        make_lines(4, [
            ("A", "The quarterly earnings call was less optimistic than expected.", "Çeyrek getiri telefoni, beklenenden daha az iyimserdi."),
            ("B", "Guidance for the next fiscal year was conservative.", "Sonraki bütçe yılı için talimat muhafazakâr idi."),
            ("A", "Headwinds in the European market affected projections.", "Avrupa pazarındaki kötü koşullar tahminleri etkiledi."),
            ("B", "Currency fluctuations added another layer of complexity.", "Döviz dalgalanmaları başka bir karmaşıklık katmandı."),
            ("A", "Investors seemed concerned about the outlook.", "Yatırımcılar görünüş hakkında endişeli görünüyor."),
            ("B", "The CEO emphasized long-term value creation.", "CEO, uzun vadeli değer yaratmayı vurguladı."),
            ("A", "Short-term pain for long-term gain is a hard sell.", "Kısa vadede acı, uzun vadede kazanç için zor satış."),
            ("B", "The stock price reflected investor sentiment.", "Hisse senedi fiyatı, yatırımcı duygusunu yansıtıyordu."),
        ]),
    ],
    "yemek": [
        make_lines(1, [
            ("A", "Sustainable agriculture practices are essential for food security.", "Sürdürülebilir tarım uygulamaları, gıda güvenliği için gerekli."),
            ("B", "Industrial farming degrades soil health over time.", "Endüstriyel tarım, zamana bağlı olarak sağlığı bozar."),
            ("A", "Regenerative agriculture can restore ecosystems.", "Yenileyici tarım, ekosistemleri geri döndürebilir."),
            ("B", "Transitioning requires significant upfront investment.", "Geçiş, büyük ön yatırım gerektirir."),
            ("A", "Government subsidies could incentivize the shift.", "Hükümet destekleri, değişimi teşvik edebilir."),
            ("B", "Consumer demand for sustainably produced food is growing.", "Sürdürülebilir şekilde üretilen gıda için tüketici talebi artıyor."),
            ("A", "Education and technical support are crucial for farmers.", "Çiftçiler için eğitim ve teknik destek önemli."),
            ("B", "The long-term benefits outweigh the initial costs.", "Uzun vadeli faydalar, ilk maliyetleri göz ardı eder."),
        ]),
        make_lines(2, [
            ("A", "Food waste accounts for nearly a third of global production.", "Gıda israfı, küresel üretimin yaklaşık üçte birini oluşturuyor."),
            ("B", "Households contribute significantly to this problem.", "Evler, bu soruna önemli ölçüde katkıda bulunmaktadır."),
            ("A", "Better meal planning can reduce household waste.", "Daha iyi öğün planlama, ev israfını azaltabilir."),
            ("B", "Understanding date labels prevents premature disposal.", "Tarih etiketlerini anlamak, erken atımayı önler."),
            ("A", "Composting diverts organic waste from landfills.", "Kompostlama, organik atıkları deponun dışına çıkarır."),
            ("B", "Restaurants can donate surplus food to shelters.", "Restoranlar, fazlasını sığınmalara bağışlayabilir."),
            ("A", "Legislation could protect donors from liability.", "Yasal düzenlemeler, bağışçıları sorumluluktan koruyabilir."),
            ("B", "Systemic change is needed at every level.", "Her seviyede sistemik değişiklik gerekli."),
        ]),
        make_lines(3, [
            ("A", "Plant-based diets are gaining popularity for health reasons.", "Bitki bazlı diyetler, sağlık nedenleriyle popülerlik kazanmaktadır."),
            ("B", "Reducing meat consumption lowers one's carbon footprint.", "Et tüketimini azaltmak, karbon ayak izini düşürür."),
            ("A", "Nutritional adequacy must be carefully planned.", "Beslenme yeterliliği, dikkatli planlanmalıdır."),
            ("B", "Vitamin B12 supplementation is often necessary.", "B12 vitamini takviyesi genellikle gerekli olur."),
            ("A", "Cultural traditions can make dietary change challenging.", "Kültürel gelenekler, diyet değişikliğini zorlaştırabilir."),
            ("B", "Gradual transition is more sustainable than abrupt change.", "Aşamalı geçiş, ani değişiklikten daha sürdürülebilirdir."),
            ("A", "Community support groups help people stick with it.", "Topluluk destek grupları, insanların devam etmesine yardımcı olur."),
            ("B", "Small changes compound over time to make a difference.", "Küçük değişiklikler, zaman içinde birikerek fark yaratar."),
        ]),
        make_lines(4, [
            ("A", "The molecular gastronomy movement revolutionized fine dining.", "Moleküler gastronomi hareketi, lüks yemeği devrimle beraber."),
            ("B", "Techniques like spherification create unexpected textures.", "Sferifikasyon gibi teknikler, beklenmedik doku yaratır."),
            ("A", "Some critics argue it prioritizes novelty over taste.", "Bazı eleştirmenler, bunun lezzet yerine yeniliği öncelikle argued."),
            ("B", "The best chefs balance innovation with respect for ingredients.", "En iyi şefler, inovasyon ile malzemelere saygı arasında denge kurar."),
            ("A", "Diners are increasingly interested in the story behind dishes.", "Yemeklerin hikayesine yaratıcı ilgi göstermektedir."),
            ("B", "Transparency about sourcing builds trust with guests.", "Kaynak konusunda şeffaflık, misafirlerle güven oluşturur."),
            ("A", "The experience extends beyond the plate itself.", "Deneyim, tabaktan öteye gider."),
            ("B", "Memorable meals engage all the senses.", "Hatırlanabilir yemekler, tüm hisleri harekete geçirir."),
        ]),
    ],
    "ulasim": [
        make_lines(1, [
            ("A", "Autonomous vehicles could transform urban mobility.", "Otonom araçlar, kentsel hareketliliği dönüştürebilir."),
            ("B", "Regulatory hurdles remain significant in most jurisdictions.", "Hukuki engeller, birçok yargı bölgesinde önemli olarak devam etmektedir."),
            ("A", "Liability in accidents is still unresolved.", "Kazalarda sorumluluk hâlâ çözülmedi."),
            ("B", "Cybersecurity is another critical concern.", "Siber güvenlik, başka kritik bir endişe kaynaktır."),
            ("A", "Public acceptance will depend on proven safety records.", "Kabul, kanıtlanmış güvenlik kayıtlarına bağlı olacaktır."),
            ("B", "Phased deployment allows for gradual adaptation.", "Aşamalı dağıtım, aşamalı uyum sağlar."),
            ("A", "Equity concerns must be addressed from the outset.", "Eşitlik endişeleri, başlangıçtan itibaren ele alınmalıdır."),
            ("B", "The technology's potential is immense, but caution is warranted.", "Teknolojinin potansiyeli büyük, ancak dikkat gerekir."),
        ]),
        make_lines(2, [
            ("A", "High-speed rail networks reduce domestic air travel.", "Yüksek hızlı demiryolu ağı, iç hatlardaki hava seyahatini azaltır."),
            ("B", "The carbon savings are substantial compared to flying.", "Uçuşla karşılaştırıldığında karbon tasarrufu büyük."),
            ("A", "Construction costs are a major barrier to implementation.", "İnşaat maliyetleri, uygulamaya büyük bir engeldir."),
            ("B", "Public-private partnerships can help finance projects.", "Ortaklıklar, projelerin finanse edilmesine yardımcı olabilir."),
            ("A", "Route selection must consider environmental impact.", "Rota seçimi, çevresel etkiyi göz önünde bulundurmalıdır."),
            ("B", "Community engagement is crucial for project acceptance.", "Proje kabulü için topluluk katılımı önemlidir."),
            ("A", "Travel time competitiveness is key to success.", "Başarı için seyahat süresinin rekabetçi olabilmesi gerekir."),
            ("B", "Long-term economic benefits justify the investment.", "Uzun vadeli ekonomik faydalar, yatırımı gerek kılar."),
        ]),
        make_lines(3, [
            ("A", "Congestion pricing can reduce traffic in city centers.", "Tıklama ücreti, şehir merkezlerinde trafiği azaltabilir."),
            ("B", "Revenue should fund public transportation improvements.", "Gelir, toplu taşıma iyileştirmelerini finanse etmelidir."),
            ("A", "Low-income drivers may be disproportionately affected.", "Düşük gelirli sürücüler orantısız derecede etkilenebilir."),
            ("B", "Exemptions or discounts could mitigate this impact.", "İstisnalar veya indirimler, bu etkiyi hafifletebilir."),
            ("A", "Alternative routes may see increased traffic.", "Alternatif rotalarda trafik artabilir."),
            ("B", "Monitoring and adjustment are essential during implementation.", "Uygulama sırasında izleme ve ayarlama gerekli."),
            ("A", "Public support increases when benefits are visible.", "Faydalar görünür olduğunda halkın desteği artar."),
            ("B", "Pilot programs can demonstrate effectiveness before full rollout.", "Pilot programlar, tam uygulama öncesi etkinliği gösterir."),
        ]),
        make_lines(4, [
            ("A", "Micromobility options are changing short-distance travel.", "Mikro hareketlilik seçenekleri, kısa mesafeli seyahatı değiştiriyor."),
            ("B", "E-scooters and e-bikes fill the last-mile gap.", "Elektrikli scooterler ve bisikletler, son kilometre boşluğunu doldurur."),
            ("A", "Safety concerns arise when infrastructure is lacking.", "Altyapı eksik olduğunda güvenlik endişeleri ortaya çıkar."),
            ("B", "Protected lanes make micromobility safer for everyone.", "Korunan şeritler, herkes için mikro hareketliliği daha güvenli hale getirir."),
            ("A", "Parking regulations need to be clear and enforced.", "Parklandırma düzenlemeleri net ve uygulanabilir olmalıdır."),
            ("B", "Data sharing between operators and cities improves planning.", "İşleticiler ve şehirler arasında veri paylaşımı, planlamayı iyileştirir."),
            ("A", "Integration with public transit is essential for seamless travel.", "Toplu taşıma ile entegrasyon, kesintisiz seyahat için gerekli."),
            ("B", "The regulatory landscape is still evolving.", "Düzenleyici manzara hâlâ gelişmektedir."),
        ]),
    ],
    "gunluk": [
        make_lines(1, [
            ("A", "Digital minimalism advocates intentional technology use.", "Dijital minimalizm, amaçlı teknoloji kullanımını destekler."),
            ("B", "Constant notifications fragment attention and increase stress.", "Sık bildirimler, dikkati parçalar ve stresi artırır."),
            ("A", "Setting boundaries with devices improves mental well-being.", "Cihazlarla sınırlar koymak, zihinsel refahı iyileştirir."),
            ("B", "Digital detoxes can reset one's relationship with technology.", "Dijital temizlik, teknoloji ile ilişkisini sıfırlayabilir."),
            ("A", "The goal isn't to eliminate technology entirely.", "Hedef, teknolojiyi tamamen kaldırmak değildir."),
            ("B", "It's about using tools that align with your values.", "Değerlerinizle uyumlu araçları kullanmaktır."),
            ("A", "Mindful consumption extends to digital content as well.", "Farklı tüketim, dijital içerikler için de geçerlidir."),
            ("B", "Small changes in habits can yield significant benefits.", "Alışkanlıklardaki küçük değişiklikler, önemli faydalar sağlayabilir."),
        ]),
        make_lines(2, [
            ("A", "Lifelong learning is essential in a rapidly changing world.", "Hayat boyu öğrenme, hızla değişen dünyada gerekli."),
            ("B", "Online platforms make education more accessible than ever.", "Çevrimiçi platformlar, eğitimi daha erişilebilir kılar."),
            ("A", "Micro-credentials allow for targeted skill development.", "Mikro kimlikler, hedefli beceri geliştirme sağlar."),
            ("B", "Employers increasingly value demonstrated competencies over degrees.", "İşverenler, diplomanın üzerinde kanıtlanmış yeterliklere daha fazla değer verir."),
            ("A", "Curiosity drives continuous personal growth.", "Merak, sürekli kişisel büyümeyi destekler."),
            ("B", "Learning how to learn is perhaps the most valuable skill.", "Öğrenmek nasıl öğrenilir, belki de en değerli beceridir."),
            ("A", "Interdisciplinary knowledge fosters innovation.", "Çok disiplinli bilgi, inovasyonu teşvik eder."),
            ("B", "Intellectual curiosity should be nurtured throughout life.", "Zihinsel merak, yaşam boyunca beslenmelidir."),
        ]),
        make_lines(3, [
            ("A", "Financial literacy is often overlooked in formal education.", "Finansal okur yazarlık, resmi eğitimde görmezden gelinmektedir."),
            ("B", "Understanding compound interest is crucial for long-term planning.", "Faiz birikimini anlamak, uzun vadeli planlama için kritiktir."),
            ("A", "Many young adults enter the workforce without budgeting skills.", "Çoğu genç yetişkin, bütçeleme becerisi olmadan iş gücüne girmektedir."),
            ("B", "Early financial education can prevent costly mistakes.", "Erken finansal eğitim, pahalı hataları önleyebilir."),
            ("A", "Credit card debt can spiral quickly if unmanaged.", "Kredi kartı borcu, yönetilmezse hızla büyüebilir."),
            ("B", "Emergency funds provide a safety net for unexpected expenses.", "Acil fonlar, beklenmeyen giderler için bir güvenlik ağı sağlar."),
            ("A", "Investing early allows compound growth to work in your favor.", "Erken yatırım yapmak, birikimli büyümenin size lehine çalışmasını sağlar."),
            ("B", "Financial independence is a worthy long-term goal.", "Finansal bağımsızlık, değerli bir uzun vadeli hedeftir."),
        ]),
        make_lines(4, [
            ("A", "Minimalist living encourages intentional consumption.", "Minimalist yaşam, amaçlı tüketimi destekler."),
            ("B", "Owning fewer possessions reduces decision fatigue.", "Daha az eşya sahibi olmak, karar yorgunluğunu azaltır."),
            ("A", "The environmental impact of overconsumption is significant.", "Fazla tüketimin çevresel etkisi büyük."),
            ("B", "Quality over quantity is a core minimalist principle.", "Miktar yerine kalite, minimalizmin ilkelerinden biridir."),
            ("A", "Decluttering can create mental space as well as physical.", "Düzenleme, fiziksel뿐İki yönde de zihinsel alan yaratabilir."),
            ("B", "Experiences often bring more lasting happiness than things.", "Deneyimler, şeylerden daha kalıcı mutluluk getirir."),
            ("A", "Minimalism isn't about deprivation but intentionality.", "Minimalizm, mahrumiyet değil, amaçlılığa doğrudur."),
            ("B", "It's a personal journey with no single right approach.", "Tek bir doğru yaklaşım yoktur, kişisel bir yolculuktur."),
        ]),
    ],
    "sohbet": [
        make_lines(1, [
            ("A", "Existential questions often arise during major life transitions.", "Büyük yaşam geçişleri sırasında varoluşsal sorular ortaya çıkar."),
            ("B", "Searching for meaning is a fundamental human drive.", "Anlam arayışı, temel bir insan crétsidir."),
            ("A", "Philosophy offers frameworks but not definitive answers.", "Felsefe çerçeveler sunar ancak kesin yanıtlar sunmaz."),
            ("B", "Personal experience often shapes one's worldview more than theory.", "Kişisel deneyim, genellikle teoriden daha fazla dünya görüşünü şekillendirir."),
            ("A", "Dialogue with others can clarify one's own thinking.", "Diğerleriyle diyalog, kendi düşüncenizi netleştirebilir."),
            ("B", "Uncertainty is inherent in the human condition.", "Belirsizlik, insan durumunun bir parçasıdır."),
            ("A", "Embracing uncertainty can lead to greater resilience.", "Belirsizliği kabullenmek, daha fazla dayanıklılığa yol açabilir."),
            ("B", "The journey itself may be more important than the destination.", "Yolculuk kendisi, hedefinden daha önemli olabilir."),
        ]),
        make_lines(2, [
            ("A", "Artificial intelligence is reshaping creative industries.", "Yapay zeka, yaratıcı endüstrileri yeniden şekillendirmektedir."),
            ("B", "AI-generated content raises questions about authorship.", "AI tarafından üretilen içerik, yazarlık soruları ortaya koyar."),
            ("A", "Can machines truly be creative, or just imitative?", "Makineler gerçekten yaratıcı olabilir mi, yoksa sadece taklit ediyor mu?"),
            ("B", "The line between human and machine creativity is blurring.", "İnsan ve makine yaratıcılığı arasındaki çizgi bulanıyor."),
            ("A", "Copyright law hasn't adapted to these new realities.", "Telif hakkı kanunu, bu yeni gerçeklere uyum sağlamadı."),
            ("B", "Artists must adapt to remain relevant in this landscape.", "Sanatçılar, bu manzarada kalıcı olmak için uyum sağlamalıdır."),
            ("A", "Collaboration between humans and AI may be the future.", "İnsan ve AI arasındaki iş birliği, gelecek olabilir."),
            ("B", "The human element remains irreplaceable in meaningful art.", "İnsan unsur, anlamlı sanatta yerini korumaktadır."),
        ]),
        make_lines(3, [
            ("A", "Social media algorithms shape what information we see.", "Sosyal medya algoritmaları, hangi bilgiyi gördüğümüzü şekillendirir."),
            ("B", "Filter bubbles reinforce existing beliefs and limit exposure.", "Filtre balonları, mevcut inançları güçlendir ve maruziyeti sınırlar."),
            ("A", "Polarization increases when people only encounter like-minded views.", "Aynı görüş sahipleriyle karşılaşıldığında extremeleşme artar."),
            ("B", "Deliberately seeking diverse perspectives counteracts this effect.", "Kasıtlı olarak çeşitli bakış açılarını aramak, bu etkiye karşı koyar."),
            ("A", "Platform design incentives engagement over truth.", "Platform tasarımı, geriye doğru etkileşimi teşvik eder."),
            ("B", "Media literacy education should start at an early age.", "Medya okur yazarlığı eğitimi erken yaşta başlamalıdır."),
            ("A", "Users must take responsibility for their information diet.", "Kullanıcılar, bilgi diyetleri için sorumluluk almalıdır."),
            ("B", "Collective action can pressure platforms to change.", "Kollektif eylem, platformların değişmesine basınç uygulayabilir."),
        ]),
        make_lines(4, [
            ("A", "Climate change anxiety is affecting mental health globally.", "İklim değişikliği endişesi, küresel olarak zihinsel sağığı etkilemektedir."),
            ("B", "Feeling overwhelmed by environmental challenges is common.", "Çevresel zorluklarla boğulmak yaygındır."),
            ("A", "Taking action, even small steps, can alleviate helplessness.", "Eylem almak, hatta küçük adımlar, güçlüklük duygusunu azaltabilir."),
            ("B", "Community initiatives provide both impact and solidarity.", "Topluluk girişimleri, hem etki hem dayanışma sağlar."),
            ("A", "Balancing awareness with self-care is essential for sustainability.", "Farkındalık ile kendi bakımı arasında denge, sürdürülebilirlik için gerekli."),
            ("B", "Hope is not a strategy, but it sustains long-term engagement.", "Umut bir strateji değil, ancak uzun vadeli katılımı destekler."),
            ("A", "Individual actions matter, but systemic change is crucial.", "Bireysel eylemler önemli, ancak sistemik değişiklik hayati önemdedir."),
            ("B", "Collective action remains our most powerful tool.", "Kollektif eylem, en güçlü aracımız halinde kalmıştır."),
        ]),
    ],
    "restoran": [
        make_lines(1, [
            ("A", "The farm-to-table concept emphasizes local, seasonal ingredients.", "Çiftlikten masaya kavramı, yerel ve mevsimsel malzemelere odaklanmaktadır."),
            ("B", "It reduces food miles and supports regional farmers.", "Yemek millerini azaltır ve bölgesel çiftçileri destekler."),
            ("A", "Chefs must adapt menus based on what's available.", "Şefler, mevcut olanlara göre menüleri uyarlamalıdır."),
            ("B", "This creates challenges for consistency across seasons.", "Bu, mevsimler arasında tutarlılık için zorluklar yaratır."),
            ("A", "Diners appreciate knowing where their food comes from.", "Misafirler, yemeklerinin nereden geldiğini bilmeyi takdir eder."),
            ("B", "Transparency builds trust between kitchen and guest.", "Şeffaflık, mutfak ve misafir arasında güven oluşturur."),
            ("A", "Higher prices reflect the true cost of sustainable production.", "Daha yüksek fiyatlar, sürdürülebilir üretimin gerçek maliyetini yansıtır."),
            ("B", "Educating customers about value is part of the challenge.", "Müşterilere değer hakkında eğitim vermek, zorlukların bir parçasıdır."),
        ]),
        make_lines(2, [
            ("A", "Food sovereignty movements advocate for local control of food systems.", "Gıda egemenliği hareketleri, gıda sistemlerinin yerel kontrollerini destekler."),
            ("B", "Corporate consolidation in agriculture threatens small farmers.", "Tarımdaki kurumsal birleşme, küçük çiftçileri tehdit eder."),
            ("A", "Seed saving preserves biodiversity and cultural heritage.", "Tohum saklama, biyolojik çeşitliliği ve kültürel mirası korur."),
            ("B", "Patent laws can restrict farmers' rights to save seeds.", "Patent kanunları, çiftçilerin tohum saklama haklarını kısıtlayabilir."),
            ("A", "Community seed exchanges strengthen local resilience.", "Topluluk tohum değişimleri, yerel dayanıklılığı güçlendirir."),
            ("B", "Policy changes are needed to support these efforts.", "Bu çabaları desteklemek için politika değişiklikleri gerekli."),
            ("A", "Grassroots organizing has already achieved some victories.", "Yerel düzenlemeler zaten bazı zaferler elde etmiştir."),
            ("B", "The movement continues to grow globally.", "Hareket küresel olarak büyümeye devam etmektedir."),
        ]),
        make_lines(3, [
            ("A", "The slow food movement counters fast-food culture.", "Yavaş gıda hareketi, fast food kültürüne karşı çıkar."),
            ("B", "It emphasizes pleasure, tradition, and sustainable production.", "Keyif, gelenek ve sürdürülebilir üretime önem verir."),
            ("A", "Meals become social events rather than mere fuel consumption.", "Yemekler, sadece yakıt tüketimi yerine sosyal etkinlikler haline gelir."),
            ("B", "Taking time to eat mindfully improves digestion and satisfaction.", "Dikkatle yemek için zaman ayırmak, sindirim ve doyumayı iyileştirir."),
            ("A", "The movement has spread to over 160 countries.", "Hareket, 160'den fazla ülkeye yayılmıştır."),
            ("B", "Local chapters preserve regional culinary traditions.", "Yerel şubeler, bölgesel mutfak geleneklerini korur."),
            ("A", "Education about food origins is a core principle.", "Gıda kökenleri hakkında eğitim, temel ilkelerindendir."),
            ("B", "Reconnecting with food sources changes eating habits.", "Gıda kaynaklarıyla yeniden bağlanmak, yeme alışkanlıklarını değiştirir."),
        ]),
        make_lines(4, [
            ("A", "Zero-waste restaurants aim to eliminate food waste entirely.", "Sıfır atık restoranlar, gıda atığını tamamen ortadan kaldırmayı hedefler."),
            ("B", "Every part of an ingredient is used creatively.", "Her malzeme parçası yaratıcı şekilde kullanılır."),
            ("A", "Composting and fermentation are key techniques.", "Kompostlama ve fermentasyon, önemli tekniklerdir."),
            ("B", "Supplier relationships are crucial for reducing packaging.", "Tedarikçi ilişkileri, ambalajı azaltmak için önemlidir."),
            ("A", "Customers are often surprised by the creativity of the dishes.", "Müşteriler, yemeklerin yaratıcılığından genellikle şaşırmaktadır."),
            ("B", "Operating costs can be higher initially but decrease over time.", "İşletme maliyetleri başlangıçta daha yüksek olabilir ancak zamanla azalır."),
            ("A", "The model demonstrates that sustainability and profitability can coexist.", "Model, sürdürülebilirlik ve karlılığın birlikte yaşayabildiğini gösterir."),
            ("B", "More restaurants are adopting these principles.", "Daha fazla restoran, bu ilkeleri benimsenmektedir."),
        ]),
    ],
    "otel": [
        make_lines(1, [
            ("A", "Sustainable hospitality practices are becoming industry standard.", "Sürdürülebilir konaklama uygulamaları, sektör standardı haline gelmektedir."),
            ("B", "Energy-efficient systems reduce operational costs significantly.", "Enerji verimli sistemler, işletme maliyetlerini önemli ölçüde azaltır."),
            ("A", "Water conservation measures are essential in drought-prone regions.", "Su koruma önlemleri, kuraklık riski olan bölgelerde gerekli."),
            ("B", "Guest participation in linen reuse programs varies widely.", "Misafirlerin bez tekrar kullanım programlarına katılımı büyük ölçüde değişiklik göstermektedir."),
            ("A", "Clear communication increases participation rates.", "Net iletişim, katılım oranlarını artırır."),
            ("B", "Certifications like LEED add credibility to sustainability claims.", "LEED gibi sertifikalar, sürdürülebilirlik taleplerine güvenilirlik ekler."),
            ("A", "The initial investment pays off over time through savings.", "İlk yatırım, zamanla tasarruf üzerinden karşılanır."),
            ("B", "Guests increasingly choose hotels based on environmental practices.", "Misafirler, çevresel uygulamalara dayalı olarak otelleri tercih etmektedir."),
        ]),
        make_lines(2, [
            ("A", "The sharing economy has disrupted traditional hospitality.", "Paylaşma ekonomisi, geleneksel konaklama sektörünü bozmuştur."),
            ("B", "Short-term rentals affect housing availability in cities.", "Kısa vadeli kiralamalar, şehirlerde konut müsakranını etkiler."),
            ("A", "Hotels must differentiate through service and experience.", "Oteller, hizmet ve deneyim üzerinden ayrım yapmalıdır."),
            ("B", "Personalization is key to guest satisfaction.", "Kişiselleştirme, misafir doyumu için anahtardır."),
            ("A", "Loyalty programs incentivize repeat business.", "Sadakat programları, tekrar işleri teşvik eder."),
            ("B", "Data privacy concerns must be addressed transparently.", "Veri gizlilik endişeleri şeffaf bir şekilde ele alınmalıdır."),
            ("A", "Technology should enhance, not replace, human interaction.", "Teknoloji, insan etkileşimini değiştirmemeli, geliştirmelidir."),
            ("B", "The human touch remains the heart of hospitality.", "İnsan dokunuşu, konaklama alanının kalbinde kalmaktadır."),
        ]),
        make_lines(3, [
            ("A", "Crisis management plans are essential for hotel operations.", "Kriz yönetimi planları, otel operasyonları için gerekli."),
            ("B", "Natural disasters can strike with little warning.", "Doğal afetler, uyarı olmadan meydana gelebilir."),
            ("A", "Staff training ensures coordinated response during emergencies.", "Personel eğitimi, acil durumlarda koordine yanıtı sağlar."),
            ("B", "Communication with guests must be clear and timely.", "Misafirlerle iletişim, net ve zamanında olmalıdır."),
            ("A", "Backup systems for power and water are critical.", "Güç ve su için yedek sistemler kritik."),
            ("B", "Insurance coverage should be reviewed annually.", "Sigorta kapsamı, yıllık gözden geçirilmelidir."),
            ("A", "Post-crisis analysis improves future preparedness.", "Kriz sonrası analiz, gelecekteki hazırlığı iyileştirir."),
            ("B", "Resilience is built through preparation and practice.", "Dayanıklılık, hazırlık ve pratikle inşa edilir."),
        ]),
        make_lines(4, [
            ("A", "The future of travel includes both virtual and physical experiences.", "Gelecekteki seyahat, sanal ve fiziksel deneyimleri içerecektir."),
            ("B", "Virtual reality can preview destinations before booking.", "Sanal gerçeklik, rezervasyon öncesi目的地ları önizleyebilir."),
            ("A", "Physical travel offers irreplaceable sensory experiences.", "Fiziksel seyahat, yerine geçemeyecek duyusal deneyimler sunar."),
            ("B", "Hybrid travel models are emerging for business travelers.", "İş seyyahları için karma seyahat modelleri ortaya çıkmaktadır."),
            ("A", "Sustainability will be a defining factor in travel choices.", "Sürdürülebilirlik, seyahat tercihlerinde belirleyici bir faktör olacaktır."),
            ("B", "Hotels must innovate to remain competitive.", "Oteller, rekabetçi kalmak için yenilik yapmalıdır."),
            ("A", "Guest expectations continue to evolve rapidly.", "Misafir beklentileri hızla gelişmeye devam etmektedir."),
            ("B", "Adaptability is the most valuable trait in this industry.", "Uyum sağlama yeteneği, bu sektördeki en değerli özelliktir."),
        ]),
    ],
}

inserted = 0
for slug, dialogues in C2.items():
    scenario_id = scenario_ids[slug]
    for dialogue_group in dialogues:
        for dialogue_no, speaker, cefr, en, tr, line_order in dialogue_group:
            cur.execute(
                "INSERT INTO dialogue_lines (scenario_id, dialogue_no, speaker, cefr, en, tr, line_order) VALUES (?, ?, ?, 'c2', ?, ?, ?)",
                (scenario_id, dialogue_no, speaker, en, tr, line_order),
            )
            inserted += 1

conn.commit()

print()
print("=== C2 Senaryo bazli durum ===")
total = 0
for slug, scenario_id in scenario_ids.items():
    count = cur.execute("SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'c2'", (scenario_id,)).fetchone()[0]
    groups = cur.execute("SELECT COUNT(DISTINCT dialogue_no) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'c2'", (scenario_id,)).fetchone()[0]
    total += count
    print(f"  {slug} (id={scenario_id}): {count} C2 cumle, {groups} diyalog grubu")

print(f"\nToplam C2 cumle: {total} (8 senaryo x 4 diyalog x 8 cumle = 256)")
print(f"Eklenen satir: {inserted}")

conn.close()