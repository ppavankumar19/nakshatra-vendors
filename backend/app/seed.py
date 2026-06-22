from slugify import slugify

from app.database import SessionLocal, engine, Base
from app.models import BusinessType, Vendor

CATEGORIES = [
    "Astrology & Vaasthu",
    "Purohith",
    "Function Halls",
    "Catering",
    "Printing Press",
    "Photography & Videography",
    "Tent House & DJ",
    "Beauty Parlour",
    "Boutique",
    "Flower Decor",
    "Mehendi",
    "Pooja Stores",
    "Event Managers",
    "Tours & Travels",
    "Skill Hub",
    "Singers & Musicians",
    "Classical Dance",
]

SAMPLE_VENDORS = [
    # ── Astrology & Vaasthu ──────────────────────────────────
    {"name": "Sri Venkateswara Jyothishyalayam", "phone": "9848012345", "location": "Hyderabad, Telangana", "category": "Astrology & Vaasthu"},
    {"name": "Mulugu Ramalingeswara Siddhanthi", "phone": "9849123456", "location": "Secunderabad, Telangana", "category": "Astrology & Vaasthu"},
    {"name": "Ravi Shankar Siddhanthi", "phone": "9866234567", "location": "Vijayawada, Andhra Pradesh", "category": "Astrology & Vaasthu"},
    {"name": "Srinivasa Vaasthu & Jyothishyam", "phone": "9885345678", "location": "Guntur, Andhra Pradesh", "category": "Astrology & Vaasthu"},
    {"name": "Sri Dattatreya Jyothish Kendra", "phone": "9848456789", "location": "Warangal, Telangana", "category": "Astrology & Vaasthu"},
    {"name": "Lakshmi Narasimha Astro Centre", "phone": "9866567890", "location": "Tirupati, Andhra Pradesh", "category": "Astrology & Vaasthu"},
    {"name": "Chaganti Astrology Services", "phone": "9849678901", "location": "Rajahmundry, Andhra Pradesh", "category": "Astrology & Vaasthu"},
    {"name": "Sri Ganapathi Vaasthu Consultancy", "phone": "9885789012", "location": "Karimnagar, Telangana", "category": "Astrology & Vaasthu"},

    # ── Purohith ─────────────────────────────────────────────
    {"name": "Veda Gayathri Purohith Services", "phone": "9848112233", "location": "Hyderabad, Telangana", "category": "Purohith"},
    {"name": "Mana Purohithulu", "phone": "9849223344", "location": "Hyderabad, Telangana", "category": "Purohith"},
    {"name": "Sri Rama Purohith Seva", "phone": "9866334455", "location": "Vijayawada, Andhra Pradesh", "category": "Purohith"},
    {"name": "Pandit Seshagiri Sharma", "phone": "9885445566", "location": "Visakhapatnam, Andhra Pradesh", "category": "Purohith"},
    {"name": "Tirumala Purohith Services", "phone": "9848556677", "location": "Tirupati, Andhra Pradesh", "category": "Purohith"},
    {"name": "Shubamasthu Purohith Services", "phone": "9866667788", "location": "Warangal, Telangana", "category": "Purohith"},
    {"name": "Sri Lakshmi Narayana Purohith", "phone": "9849778899", "location": "Guntur, Andhra Pradesh", "category": "Purohith"},

    # ── Function Halls ───────────────────────────────────────
    {"name": "Greenlands Function Hall", "phone": "9848211122", "location": "Vijayawada, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Mana Kalyana Vedika", "phone": "9849322233", "location": "Vijayawada, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Veduka Function Hall", "phone": "9866433344", "location": "Vijayawada, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Sri Lakshmi Convention Centre", "phone": "9885544455", "location": "Hyderabad, Telangana", "category": "Function Halls"},
    {"name": "RSD Grand Function Hall", "phone": "9848655566", "location": "Vijayawada, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Padmavathi Convention Hall", "phone": "9866766677", "location": "Tirupati, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Namo Residency Banquet", "phone": "9849877788", "location": "Vijayawada, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Sri Venkateswara Function Hall", "phone": "9885988899", "location": "Warangal, Telangana", "category": "Function Halls"},
    {"name": "Daspalla Convention Centre", "phone": "9848099900", "location": "Visakhapatnam, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Golkonda Convention Hall", "phone": "9866100011", "location": "Hyderabad, Telangana", "category": "Function Halls"},
    {"name": "Anne Vaari Kalyana Mandapam", "phone": "9849211122", "location": "Vijayawada, Andhra Pradesh", "category": "Function Halls"},
    {"name": "Novotel Convention Centre", "phone": "9885322233", "location": "Hyderabad, Telangana", "category": "Function Halls"},

    # ── Catering ─────────────────────────────────────────────
    {"name": "KSN Iyengar Catering", "phone": "9848311122", "location": "Hyderabad, Telangana", "category": "Catering"},
    {"name": "Rayalaseema Ruchulu", "phone": "9849422233", "location": "Hyderabad, Telangana", "category": "Catering"},
    {"name": "Aadhya Caterers", "phone": "9866533344", "location": "Hyderabad, Telangana", "category": "Catering"},
    {"name": "Sneha Caterers", "phone": "9885644455", "location": "Secunderabad, Telangana", "category": "Catering"},
    {"name": "Gayathri Caterers", "phone": "9848755566", "location": "Hyderabad, Telangana", "category": "Catering"},
    {"name": "Sri Annapurna Catering Services", "phone": "9866866677", "location": "Vijayawada, Andhra Pradesh", "category": "Catering"},
    {"name": "Sai Krishna Catering", "phone": "9849977788", "location": "Guntur, Andhra Pradesh", "category": "Catering"},
    {"name": "Deepali Caterers", "phone": "9885088899", "location": "Hyderabad, Telangana", "category": "Catering"},
    {"name": "Hema Caterers", "phone": "9848199900", "location": "Hyderabad, Telangana", "category": "Catering"},
    {"name": "Sri Venkateshwara Catering", "phone": "9866200011", "location": "Visakhapatnam, Andhra Pradesh", "category": "Catering"},
    {"name": "Aishwarya Caterers", "phone": "9849311122", "location": "Warangal, Telangana", "category": "Catering"},
    {"name": "Subbayya Gari Hotel Catering", "phone": "9885422233", "location": "Rajahmundry, Andhra Pradesh", "category": "Catering"},
    {"name": "Sri Balaji Catering Works", "phone": "9848533344", "location": "Tirupati, Andhra Pradesh", "category": "Catering"},
    {"name": "The Good Food Project", "phone": "9866644455", "location": "Hyderabad, Telangana", "category": "Catering"},

    # ── Printing Press ───────────────────────────────────────
    {"name": "Sri Lakshmi Wedding Cards", "phone": "9848411122", "location": "Hyderabad, Telangana", "category": "Printing Press"},
    {"name": "Balaji Print House", "phone": "9849522233", "location": "Vijayawada, Andhra Pradesh", "category": "Printing Press"},
    {"name": "Sai Graphics & Printing", "phone": "9866633344", "location": "Visakhapatnam, Andhra Pradesh", "category": "Printing Press"},
    {"name": "Prabha Print Palace", "phone": "9885744455", "location": "Guntur, Andhra Pradesh", "category": "Printing Press"},
    {"name": "Royal Cards & Printers", "phone": "9848855566", "location": "Warangal, Telangana", "category": "Printing Press"},

    # ── Photography & Videography ────────────────────────────
    {"name": "Creative Cloud Designs", "phone": "9848511122", "location": "Vijayawada, Andhra Pradesh", "category": "Photography & Videography"},
    {"name": "Artsylens Photography", "phone": "9849622233", "location": "Hyderabad, Telangana", "category": "Photography & Videography"},
    {"name": "RJ Wedding Films", "phone": "9866733344", "location": "Hyderabad, Telangana", "category": "Photography & Videography"},
    {"name": "Saikrishna Studios", "phone": "9885844455", "location": "Vijayawada, Andhra Pradesh", "category": "Photography & Videography"},
    {"name": "Wedding Stories Studio", "phone": "9848955566", "location": "Vijayawada, Andhra Pradesh", "category": "Photography & Videography"},
    {"name": "Pixel Perfect Studios", "phone": "9866066677", "location": "Visakhapatnam, Andhra Pradesh", "category": "Photography & Videography"},
    {"name": "Srinu Sunkara Photography", "phone": "9849177788", "location": "Vijayawada, Andhra Pradesh", "category": "Photography & Videography"},
    {"name": "Lens Magic Photography", "phone": "9885288899", "location": "Warangal, Telangana", "category": "Photography & Videography"},
    {"name": "CineWed Productions", "phone": "9848399900", "location": "Hyderabad, Telangana", "category": "Photography & Videography"},
    {"name": "Godavari Photo Studio", "phone": "9866400011", "location": "Rajahmundry, Andhra Pradesh", "category": "Photography & Videography"},

    # ── Tent House & DJ ──────────────────────────────────────
    {"name": "Sri Dhanalakshmi Tent House", "phone": "9848611122", "location": "Hyderabad, Telangana", "category": "Tent House & DJ"},
    {"name": "Goutham Events & Decorations", "phone": "9849722233", "location": "Hyderabad, Telangana", "category": "Tent House & DJ"},
    {"name": "DJ Rahul Sound & Lights", "phone": "9866833344", "location": "Hyderabad, Telangana", "category": "Tent House & DJ"},
    {"name": "Mahalakshmi Tent House", "phone": "9885944455", "location": "Vijayawada, Andhra Pradesh", "category": "Tent House & DJ"},
    {"name": "Elite Sound & DJ", "phone": "9848055566", "location": "Visakhapatnam, Andhra Pradesh", "category": "Tent House & DJ"},
    {"name": "Sai Baba Tent House", "phone": "9866166677", "location": "Warangal, Telangana", "category": "Tent House & DJ"},
    {"name": "Royal Events Hyderabad", "phone": "9849277788", "location": "Hyderabad, Telangana", "category": "Tent House & DJ"},

    # ── Beauty Parlour ───────────────────────────────────────
    {"name": "Simeens Beauty Parlour", "phone": "9848711122", "location": "Hyderabad, Telangana", "category": "Beauty Parlour"},
    {"name": "Fiza Beauty Parlour", "phone": "9849822233", "location": "Hyderabad, Telangana", "category": "Beauty Parlour"},
    {"name": "Tanveer Bridal Studio", "phone": "9866933344", "location": "Hyderabad, Telangana", "category": "Beauty Parlour"},
    {"name": "Lakshmi's Beauty Studio", "phone": "9885044455", "location": "Vijayawada, Andhra Pradesh", "category": "Beauty Parlour"},
    {"name": "Glamour Touch Beauty Salon", "phone": "9848155566", "location": "Visakhapatnam, Andhra Pradesh", "category": "Beauty Parlour"},
    {"name": "Divya's Bridal Makeup", "phone": "9866266677", "location": "Guntur, Andhra Pradesh", "category": "Beauty Parlour"},
    {"name": "Anitha's Beauty Parlour", "phone": "9849377788", "location": "Warangal, Telangana", "category": "Beauty Parlour"},
    {"name": "Malika's Beauty Parlour", "phone": "9885488899", "location": "Hyderabad, Telangana", "category": "Beauty Parlour"},

    # ── Boutique ─────────────────────────────────────────────
    {"name": "Kalanjali Boutique", "phone": "9848811122", "location": "Hyderabad, Telangana", "category": "Boutique"},
    {"name": "Radha Designer Boutique", "phone": "9849922233", "location": "Vijayawada, Andhra Pradesh", "category": "Boutique"},
    {"name": "Pochampally Handlooms", "phone": "9866033344", "location": "Hyderabad, Telangana", "category": "Boutique"},
    {"name": "Sri Mahalakshmi Textiles", "phone": "9885144455", "location": "Guntur, Andhra Pradesh", "category": "Boutique"},
    {"name": "Kanchi Kamakshi Silks", "phone": "9848255566", "location": "Tirupati, Andhra Pradesh", "category": "Boutique"},
    {"name": "Mandir Ethnic Wear", "phone": "9866366677", "location": "Visakhapatnam, Andhra Pradesh", "category": "Boutique"},

    # ── Flower Decor ─────────────────────────────────────────
    {"name": "Hyderabad Flower Decor", "phone": "9848911122", "location": "Hyderabad, Telangana", "category": "Flower Decor"},
    {"name": "Fresh Petals Decorators", "phone": "9849022233", "location": "Hyderabad, Telangana", "category": "Flower Decor"},
    {"name": "Vizag Flower Decoration", "phone": "9866133344", "location": "Visakhapatnam, Andhra Pradesh", "category": "Flower Decor"},
    {"name": "Sri Sai Flower Decor", "phone": "9885244455", "location": "Vijayawada, Andhra Pradesh", "category": "Flower Decor"},
    {"name": "Pushpa Decorations", "phone": "9848355566", "location": "Warangal, Telangana", "category": "Flower Decor"},
    {"name": "Temple Flower Works", "phone": "9866466677", "location": "Tirupati, Andhra Pradesh", "category": "Flower Decor"},

    # ── Mehendi ──────────────────────────────────────────────
    {"name": "Ajay Mehandi Art", "phone": "9849011122", "location": "Hyderabad, Telangana", "category": "Mehendi"},
    {"name": "Mehendi by Reshma", "phone": "9849122233", "location": "Hyderabad, Telangana", "category": "Mehendi"},
    {"name": "Sultana Mehendi Artist", "phone": "9866233344", "location": "Vijayawada, Andhra Pradesh", "category": "Mehendi"},
    {"name": "Priya's Henna Art", "phone": "9885344455", "location": "Visakhapatnam, Andhra Pradesh", "category": "Mehendi"},
    {"name": "Ameena Mehendi Works", "phone": "9848455566", "location": "Warangal, Telangana", "category": "Mehendi"},

    # ── Pooja Stores ─────────────────────────────────────────
    {"name": "Sri Venkateswara Pooja Store", "phone": "9849111222", "location": "Hyderabad, Telangana", "category": "Pooja Stores"},
    {"name": "Om Sai Pooja Stores", "phone": "9849222333", "location": "Vijayawada, Andhra Pradesh", "category": "Pooja Stores"},
    {"name": "Tirumala Pooja Samagri", "phone": "9866333444", "location": "Tirupati, Andhra Pradesh", "category": "Pooja Stores"},
    {"name": "Giri Trading Agency", "phone": "9885444555", "location": "Hyderabad, Telangana", "category": "Pooja Stores"},

    # ── Event Managers ───────────────────────────────────────
    {"name": "Elite Events India", "phone": "9849211222", "location": "Visakhapatnam, Andhra Pradesh", "category": "Event Managers"},
    {"name": "Vizag Daymakers Events", "phone": "9849322333", "location": "Visakhapatnam, Andhra Pradesh", "category": "Event Managers"},
    {"name": "Grand Events Management", "phone": "9866433444", "location": "Hyderabad, Telangana", "category": "Event Managers"},
    {"name": "Dream Weddings Planner", "phone": "9885544555", "location": "Hyderabad, Telangana", "category": "Event Managers"},
    {"name": "Sai Events & Wedding Planners", "phone": "9848655666", "location": "Vijayawada, Andhra Pradesh", "category": "Event Managers"},
    {"name": "Magizhchi Events", "phone": "9866766777", "location": "Guntur, Andhra Pradesh", "category": "Event Managers"},
    {"name": "Celebrate Events", "phone": "9849877888", "location": "Warangal, Telangana", "category": "Event Managers"},

    # ── Tours & Travels ──────────────────────────────────────
    {"name": "Happy Vacations Tours & Travels", "phone": "9849311222", "location": "Vijayawada, Andhra Pradesh", "category": "Tours & Travels"},
    {"name": "Vijayawada Car Travels", "phone": "9849422333", "location": "Vijayawada, Andhra Pradesh", "category": "Tours & Travels"},
    {"name": "VRCR Travels", "phone": "9866533444", "location": "Vijayawada, Andhra Pradesh", "category": "Tours & Travels"},
    {"name": "Tirumala Balaji Travels", "phone": "9885644555", "location": "Hyderabad, Telangana", "category": "Tours & Travels"},
    {"name": "SVR Travels", "phone": "9848755666", "location": "Hyderabad, Telangana", "category": "Tours & Travels"},
    {"name": "Vizag Travels & Tourism", "phone": "9866866777", "location": "Visakhapatnam, Andhra Pradesh", "category": "Tours & Travels"},
    {"name": "SP Holidays", "phone": "9849977888", "location": "Hyderabad, Telangana", "category": "Tours & Travels"},
    {"name": "Srinivasa Travels", "phone": "9885088999", "location": "Tirupati, Andhra Pradesh", "category": "Tours & Travels"},

    # ── Skill Hub ────────────────────────────────────────────
    {"name": "Saraswati Music Academy", "phone": "9849411222", "location": "Hyderabad, Telangana", "category": "Skill Hub"},
    {"name": "Nritya Kala Dance School", "phone": "9849522333", "location": "Hyderabad, Telangana", "category": "Skill Hub"},
    {"name": "Kalakshetra Fine Arts", "phone": "9866633444", "location": "Vijayawada, Andhra Pradesh", "category": "Skill Hub"},
    {"name": "Yoga Vidya Niketan", "phone": "9885744555", "location": "Visakhapatnam, Andhra Pradesh", "category": "Skill Hub"},
    {"name": "Andhra Cooking Academy", "phone": "9848855666", "location": "Guntur, Andhra Pradesh", "category": "Skill Hub"},
    {"name": "VELS Language Academy", "phone": "9866966777", "location": "Hyderabad, Telangana", "category": "Skill Hub"},

    # ── Singers & Musicians ──────────────────────────────────
    {"name": "Nadaswaram Maestro Sheik Mahaboob", "phone": "9849511222", "location": "Hyderabad, Telangana", "category": "Singers & Musicians"},
    {"name": "Bhajan Mandali Suresh Kumar", "phone": "9849622333", "location": "Visakhapatnam, Andhra Pradesh", "category": "Singers & Musicians"},
    {"name": "Sai Swaraalu Musical Group", "phone": "9866733444", "location": "Hyderabad, Telangana", "category": "Singers & Musicians"},
    {"name": "Sri Thyagaraja Band Set", "phone": "9885844555", "location": "Vijayawada, Andhra Pradesh", "category": "Singers & Musicians"},
    {"name": "Raga Sudha Classical Group", "phone": "9848955666", "location": "Hyderabad, Telangana", "category": "Singers & Musicians"},
    {"name": "Mangala Vaadyam Troupe", "phone": "9866066777", "location": "Warangal, Telangana", "category": "Singers & Musicians"},

    # ── Classical Dance ──────────────────────────────────────
    {"name": "Nritya Bharathi Dance Academy", "phone": "9849611222", "location": "Hyderabad, Telangana", "category": "Classical Dance"},
    {"name": "Kalavaahini Dance Troupe", "phone": "9849722333", "location": "Vijayawada, Andhra Pradesh", "category": "Classical Dance"},
    {"name": "Nataraja Dance Academy", "phone": "9866833444", "location": "Visakhapatnam, Andhra Pradesh", "category": "Classical Dance"},
    {"name": "Andhra Jaanapada Kala Mandali", "phone": "9885944555", "location": "Guntur, Andhra Pradesh", "category": "Classical Dance"},
    {"name": "Rhythm Dance Crew", "phone": "9848055666", "location": "Hyderabad, Telangana", "category": "Classical Dance"},
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        if db.query(BusinessType).count() > 0:
            print("Database already seeded. Skipping.")
            return

        category_map: dict[str, int] = {}
        for cat_name in CATEGORIES:
            bt = BusinessType(name=cat_name, slug=slugify(cat_name))
            db.add(bt)
            db.flush()
            category_map[cat_name] = bt.id

        for v in SAMPLE_VENDORS:
            vendor = Vendor(
                name=v["name"],
                phone=v["phone"],
                location=v["location"],
                category_id=category_map.get(v["category"]),
            )
            db.add(vendor)

        db.commit()
        print(f"Seeded {len(CATEGORIES)} categories, {len(SAMPLE_VENDORS)} vendors.")

    except Exception as e:
        db.rollback()
        print(f"Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
