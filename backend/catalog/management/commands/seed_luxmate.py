from django.core.management.base import BaseCommand
from django.utils.text import slugify
from catalog.models import Product, Category, ProductVariant, ProductImage
try:
    from catalog.models import Brand
except ImportError:
    Brand = None

class Command(BaseCommand):
    help = "Seed Luxmate catalogue products, variants, images"

    def handle(self, *args, **opts):
        def get_category(name):
            slug = slugify(name)
            obj, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            return obj

        cat_led = get_category("LED Lighting")
        cat_switches = get_category("Switches & Sockets")
        cat_ext = get_category("Extension & Accessories")
        cat_testers = get_category("Testers")
        cat_lighting_acc = get_category("Lighting Accessories")

        brand_obj = None
        if Brand:
            brand_obj, _ = Brand.objects.get_or_create(name="Luxmate", defaults={"slug": "luxmate"})

        products_data = [
            {
                "name": "Luxmate LED Lamp", "sku": "LX-LED", "category": cat_led,
                "description": "LED Lamp available in 3W, 5W, 7W, 9W, 12W, 15W, 18W, 22W. Rated Voltage 220V-240 AC, Efficacy ≥100lm/watt, Lifetime 25,000 hours, CRI 80%, Power Factor ≥0.5, Color Temperature 6500K.",
                "warranty": "1 Year",
                "variants": [("3W","LX-LED-3W",180,150,200),("5W","LX-LED-5W",210,180,200),("7W","LX-LED-7W",260,220,200),("9W","LX-LED-9W",310,270,200),("12W","LX-LED-12W",350,300,200),("15W","LX-LED-15W",420,360,200),("18W","LX-LED-18W",480,420,200),("22W","LX-LED-22W",560,490,200)],
                "image": "catalogue/catalogue_page_3.jpg",
            },
            {
                "name": "Luxmate Lotus AC/DC LED Lamp", "sku": "LX-LOTUS", "category": cat_led,
                "description": "Lotus AC/DC LED Lamp 12W. Works on AC and DC, 220V-240 AC, ≥100lm/watt, 25,000h, CRI 80%, PF ≥0.5, 6500K.",
                "warranty": "1 Year",
                "variants": [("12W","LX-LOTUS-12W",450,390,150)],
                "image": "catalogue/catalogue_page_3.jpg",
            },
            {
                "name": "Luxmate Capsule LED Lamp", "sku": "LX-CAPSULE", "category": cat_led,
                "description": "Capsule LED Lamp 16W. 220V-240 AC, ≥100lm/watt, 25,000h, CRI 80%, PF ≥0.5, 6500K.",
                "warranty": "1 Year",
                "variants": [("16W","LX-CAPSULE-16W",520,460,150)],
                "image": "catalogue/catalogue_page_3.jpg",
            },
            {
                "name": "Luxmate T-Shape LED Lamp", "sku": "LX-TSHAPE", "category": cat_led,
                "description": "T-Shape LED Lamp available in 20W, 30W, 40W, 50W. 220V-240 AC, ≥100lm/watt, 25,000h, CRI 80%, PF ≥0.5, 6500K.",
                "warranty": "1 Year",
                "variants": [("20W","LX-TSHAPE-20W",600,530,120),("30W","LX-TSHAPE-30W",850,760,120),("40W","LX-TSHAPE-40W",1050,930,100),("50W","LX-TSHAPE-50W",1250,1120,100)],
                "image": "catalogue/catalogue_page_3.jpg",
            },
            {
                "name": "Luxmate Super Smart AC/DC LED", "sku": "LX-SUPERSMART", "category": cat_led,
                "description": "Super Smart AC/DC LED 11W / 16W. 220V-240 AC, ≥100lm/watt, 25,000h, CRI 80%, PF ≥0.5, 6500K.",
                "warranty": "1 Year",
                "variants": [("11W","LX-SUPERSMART-11W",420,370,150),("16W","LX-SUPERSMART-16W",540,480,150)],
                "image": "catalogue/catalogue_page_3.jpg",
            },
            {
                "name": "Luxmate Premium Linear LED Tube Light", "sku": "LX-TUBE", "category": cat_led,
                "description": "Premium Linear LED Tube Light 40W. 220V-240 AC, ≥100lm/watt, 25,000h, CRI 80%, PF ≥0.5, 6500K.",
                "warranty": "1 Year",
                "variants": [("40W","LX-TUBE-40W",980,860,100)],
                "image": "catalogue/catalogue_page_3.jpg",
            },
            {
                "name": "Luxmate Night Lamp", "sku": "LX-NIGHT", "category": cat_led,
                "description": "Night Lamp 1W. 220V AC, 25,000 hours, green.",
                "warranty": "1 Year",
                "variants": [("1W","LX-NIGHT-1W",120,100,300)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate GLS Clear Bulb", "sku": "LX-GLS", "category": cat_lighting_acc,
                "description": "GLS/Clear Bulb available in 25W, 40W, 60W, 100W, 200W. 220V-240 AC, 50/60Hz, IEC Standard, warm color.",
                "warranty": "6 Months",
                "variants": [("25W","LX-GLS-25W",90,75,400),("40W","LX-GLS-40W",110,90,400),("60W","LX-GLS-60W",140,115,350),("100W","LX-GLS-100W",190,160,250),("200W","LX-GLS-200W",260,220,150)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate PC Piano Switch", "sku": "LX-PIANO-SWITCH", "category": cat_switches,
                "description": "PC Piano Switch, 220V-240 AC, 6A, 50/60Hz.", "warranty": "1 Year",
                "variants": [("6A","LX-PIANO-SWITCH",230,195,500)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate PC Piano Socket", "sku": "LX-PIANO-SOCKET", "category": cat_switches,
                "description": "PC Piano Socket, 220V-240 AC, 6A, 50/60Hz.", "warranty": "1 Year",
                "variants": [("6A","LX-PIANO-SOCKET",260,220,500)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate PC Piano Indicator", "sku": "LX-PIANO-INDICATOR", "category": cat_switches,
                "description": "PC Piano Indicator, 220V-240 AC, 6A, 50/60Hz.", "warranty": "1 Year",
                "variants": [("6A","LX-PIANO-INDICATOR",210,180,300)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate PC Piano Fuse", "sku": "LX-PIANO-FUSE", "category": cat_switches,
                "description": "PC Piano Fuse, 220V-240 AC, 6A, 50/60Hz.", "warranty": "1 Year",
                "variants": [("6A","LX-PIANO-FUSE",240,205,300)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate PC Piano Fan Dimmer", "sku": "LX-PIANO-DIMMER", "category": cat_switches,
                "description": "PC Piano Fan Dimmer, 220V-240 AC, 6A, 50/60Hz.", "warranty": "1 Year",
                "variants": [("6A","LX-PIANO-DIMMER",520,455,200)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate Mini Fan Dimmer", "sku": "LX-MINI-DIMMER", "category": cat_switches,
                "description": "Mini Fan Dimmer, 220V-240 AC, 6A, 50/60Hz.", "warranty": "1 Year",
                "variants": [("6A","LX-MINI-DIMMER",480,420,200)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate Bed Switch", "sku": "LX-BED-SWITCH", "category": cat_switches,
                "description": "Bed Switch, 220V-240 AC, 6A, 50/60Hz.", "warranty": "1 Year",
                "variants": [("6A","LX-BED-SWITCH",180,150,400)],
                "image": "catalogue/catalogue_page_4.jpg",
            },
            {
                "name": "Luxmate Smart Tester (Electric Line Tester)", "sku": "LX-TESTER", "category": cat_testers,
                "description": "Smart Tester / Electric Line Tester, 100V-250 AC, Neon Lamp, Protected from Electric Shock.",
                "warranty": "6 Months",
                "variants": [("100-250V","LX-TESTER-SMART",220,185,300)],
                "image": "catalogue/catalogue_page_5.jpg",
            },
            {
                "name": "Luxmate Power Cord TMC-337", "sku": "LX-POWERCORD", "category": cat_ext,
                "description": "Power Cord TMC-337, 40+ inch, 20 Core, 220-250V AC, 10A, PVC/LD.",
                "warranty": "1 Year",
                "variants": [("10A","LX-POWERCORD",450,390,300)],
                "image": "catalogue/catalogue_page_5.jpg",
            },
            {
                "name": "Luxmate Exclusive Extension Socket", "sku": "LX-EXT-EX", "category": cat_ext,
                "description": "Exclusive Extension Socket available in 3 & 4 Point. 100V-250 AC, 10A, 2000W, Universal Socket, 2.5/3 ft cable.",
                "warranty": "1 Year",
                "variants": [("3-Point","LX-EXT-EX-3",620,540,250),("4-Point","LX-EXT-EX-4",720,630,250)],
                "image": "catalogue/catalogue_page_5.jpg",
            },
            {
                "name": "Luxmate Premium Extension Socket", "sku": "LX-EXT-PR", "category": cat_ext,
                "description": "Premium Extension Socket available in 3 & 4 Point. 100V-250 AC, 10A, 2000W, Universal Socket, 2.5/3 ft cable.",
                "warranty": "1 Year",
                "variants": [("3-Point","LX-EXT-PR-3",680,600,250),("4-Point","LX-EXT-PR-4",780,690,250)],
                "image": "catalogue/catalogue_page_5.jpg",
            },
        ]

        variant_fields = [f.name for f in ProductVariant._meta.fields]
        image_fields = [f.name for f in ProductImage._meta.fields]

        for pdata in products_data:
            defaults = {
                "name": pdata["name"],
                "category": pdata["category"],
                "description": pdata["description"],
                "warranty": pdata["warranty"],
                "status": "APPROVED",
            }
            if brand_obj is not None:
                defaults["brand"] = brand_obj
            product, _ = Product.objects.update_or_create(sku=pdata["sku"], defaults=defaults)
            if not product.slug:
                product.slug = slugify(f"{pdata['name']}-{pdata['sku']}")
                product.save()

            for vlabel, vsku, vprice, vdealer, vstock in pdata["variants"]:
                vdefaults = {}
                if "price" in variant_fields: vdefaults["price"] = vprice
                if "dealer_price" in variant_fields: vdefaults["dealer_price"] = vdealer
                if "stock" in variant_fields: vdefaults["stock"] = vstock
                if "watt" in variant_fields: vdefaults["watt"] = vlabel
                if "sku" in variant_fields: vdefaults["sku"] = vsku
                lookup = {"product": product}
                if "sku" in variant_fields: lookup["sku"] = vsku
                ProductVariant.objects.update_or_create(**lookup, defaults=vdefaults)

            if "image" in image_fields:
                ProductImage.objects.update_or_create(
                    product=product, display_order=1,
                    defaults={"image": pdata["image"], "alt_text": product.name}
                )

        self.stdout.write(self.style.SUCCESS("✅ Seeded Luxmate catalogue products, variants, images"))
