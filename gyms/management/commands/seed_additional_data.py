import os
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from gyms.models import Gym, Amenity, Staff
from plans.models import MembershipPlan
from members.models import Member, Subscription

class Command(BaseCommand):
    help = 'Seeds database with additional gym locations, staff, plans, and members without clearing existing data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Checking for existing Super Admin...')
        super_admin_user = User.objects.filter(email='superadmin@gymos.com').first()
        if not super_admin_user:
            self.stdout.write('Super Admin not found. Creating Super Admin...')
            super_admin_user = User.objects.create_superuser(
                email='superadmin@gymos.com',
                password='GymOS@1234',
                full_name='Super Admin User',
                phone='+91 9999999999'
            )

        # 1. Create Gym 2: Titan Fitness Club
        self.stdout.write('Checking and seeding Titan Fitness Club...')
        titan_gym, created = Gym.objects.get_or_create(
            slug='titan-fitness-club',
            defaults={
                'name': 'Titan Fitness Club',
                'email': 'info@titanfitness.com',
                'phone': '+91 7987654321',
                'address': '302, Sunrise Mall, Satellite',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'pincode': '380015',
                'description': 'A high-performance training ground with top-of-the-line free weights, hammer strength equipment, and a cardio zone.',
                'logo_url': 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=120&auto=format&fit=crop&q=60',
                'operating_hours': {
                    "mon": "05:30-22:30",
                    "tue": "05:30-22:30",
                    "wed": "05:30-22:30",
                    "thu": "05:30-22:30",
                    "fri": "05:30-22:30",
                    "sat": "06:00-21:00",
                    "sun": "07:00-15:00"
                },
                'created_by': super_admin_user
            }
        )

        if created:
            self.stdout.write('Titan Fitness Club created. Adding amenities...')
            amenity_choices = [
                ('weights', 'Free Weights Area'),
                ('cardio', 'Cardio Deck'),
                ('locker', 'Premium Lockers'),
                ('wifi', 'High-Speed Wi-Fi'),
                ('shower', 'Hot Showers'),
            ]
            for slug, label in amenity_choices:
                Amenity.objects.get_or_create(gym=titan_gym, icon_slug=slug, label=label)

        # 2. Create Gym 3: Gold's Strength Gym
        self.stdout.write('Checking and seeding Golds Strength Gym...')
        golds_gym, created = Gym.objects.get_or_create(
            slug='golds-strength-gym',
            defaults={
                'name': "Gold's Strength Gym",
                'email': 'contact@goldsgymamd.com',
                'phone': '+91 7999888777',
                'address': 'Ground Floor, Shivalik Plaza, Bodakdev',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'pincode': '380054',
                'description': 'Old-school bodybuilding and modern fitness training merged. Featuring legendary equipment and expert trainers.',
                'logo_url': 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=120&auto=format&fit=crop&q=60',
                'operating_hours': {
                    "mon": "06:00-22:00",
                    "tue": "06:00-22:00",
                    "wed": "06:00-22:00",
                    "thu": "06:00-22:00",
                    "fri": "06:00-22:00",
                    "sat": "06:00-22:00",
                    "sun": "08:00-18:00"
                },
                'created_by': super_admin_user
            }
        )

        if created:
            self.stdout.write("Gold's Strength Gym created. Adding amenities...")
            amenity_choices = [
                ('weights', 'Heavy Free Weights'),
                ('cardio', 'Cardio Zone'),
                ('locker', 'Locker Rooms'),
                ('sauna', 'Steam & Sauna'),
                ('shower', 'Showers'),
            ]
            for slug, label in amenity_choices:
                Amenity.objects.get_or_create(gym=golds_gym, icon_slug=slug, label=label)

        # 3. Create Additional Staff Users & Profiles
        self.stdout.write('Seeding staff profiles...')
        
        staff_titan_user, _ = User.objects.get_or_create(
            email='staff_titan@gymos.com',
            defaults={
                'full_name': 'Rajesh Patel',
                'phone': '+91 8111111111',
                'role': 'admin',
                'is_staff': True
            }
        )
        if _:
            staff_titan_user.set_password('GymOS@1234')
            staff_titan_user.save()
        Staff.objects.get_or_create(user=staff_titan_user, gym=titan_gym, defaults={'designation': 'manager', 'is_active': True})

        staff_golds_user, _ = User.objects.get_or_create(
            email='staff_golds@gymos.com',
            defaults={
                'full_name': 'Karan Malhotra',
                'phone': '+91 8222222222',
                'role': 'admin',
                'is_staff': True
            }
        )
        if _:
            staff_golds_user.set_password('GymOS@1234')
            staff_golds_user.save()
        Staff.objects.get_or_create(user=staff_golds_user, gym=golds_gym, defaults={'designation': 'manager', 'is_active': True})

        # 4. Create Additional Membership Plans
        self.stdout.write('Seeding membership plans...')
        
        # Titan Gym Plans
        plan_titan_stud, _ = MembershipPlan.objects.get_or_create(
            gym=titan_gym,
            name='Student Monthly',
            defaults={
                'description': 'Discounted monthly plan for high school and university students. Valid ID required.',
                'price': 799.00,
                'duration_days': 30,
                'features': ['Cardio Deck Access', 'Free Weights Area', 'Locker Room Access'],
                'is_active': True,
                'is_featured': False
            }
        )
        plan_titan_couple, _ = MembershipPlan.objects.get_or_create(
            gym=titan_gym,
            name='Couple Gold Quarterly',
            defaults={
                'description': 'Quarterly membership package for couples or training partners.',
                'price': 4999.00,
                'duration_days': 90,
                'features': ['All Access Gym Area', 'Sauna Room Access', '2 Personal Training Guest Passes'],
                'is_active': True,
                'is_featured': True
            }
        )
        plan_titan_vip, _ = MembershipPlan.objects.get_or_create(
            gym=titan_gym,
            name='Titan VIP Annual',
            defaults={
                'description': 'Top level annual gym package with full privileges.',
                'price': 12000.00,
                'duration_days': 365,
                'features': ['Unlimited Access to Gym Floor', 'Free Smart Lockers', '10 Free Personal Trainer Sessions', 'Unlimited High-Speed Wi-Fi', 'Complimentary Protein Shakes'],
                'is_active': True,
                'is_featured': False
            }
        )

        # Gold's Gym Plans
        plan_golds_std, _ = MembershipPlan.objects.get_or_create(
            gym=golds_gym,
            name='Standard Monthly',
            defaults={
                'description': 'Regular monthly gym access with equipment guide support.',
                'price': 1500.00,
                'duration_days': 30,
                'features': ['Cardio Deck Access', 'Free Weights Area', 'Steam & Sauna Room Access'],
                'is_active': True,
                'is_featured': True
            }
        )
        plan_golds_half, _ = MembershipPlan.objects.get_or_create(
            gym=golds_gym,
            name='Half-Yearly Power',
            defaults={
                'description': '6-Month power builder package.',
                'price': 7500.00,
                'duration_days': 180,
                'features': ['All Access Gym Privileges', 'Locker & Steam Bath Access', '3 Free PT Classes'],
                'is_active': True,
                'is_featured': False
            }
        )

        # 5. Create Additional Members and Subscriptions
        self.stdout.write('Seeding additional member accounts & subscription records...')
        today = timezone.now().date()

        # Helper to safely create member & subscription
        def add_member_flow(email, full_name, phone, dob, gender, address, gym, plan, sub_status, offset_days=0):
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'full_name': full_name,
                    'phone': phone,
                    'role': 'member'
                }
            )
            if created:
                user.set_password('GymOS@1234')
                user.save()

            member, m_created = Member.objects.get_or_create(
                user=user,
                defaults={
                    'gym': gym,
                    'date_of_birth': dob,
                    'gender': gender,
                    'address': address,
                    'emergency_contact_name': 'Parent / Guardian',
                    'emergency_contact_phone': '+91 9988998899',
                    'is_active': True
                }
            )

            # Assign subscription
            start_date = today + timedelta(days=offset_days)
            end_date = start_date + timedelta(days=plan.duration_days)
            Subscription.objects.get_or_create(
                member=member,
                plan=plan,
                start_date=start_date,
                end_date=end_date,
                defaults={'status': sub_status}
            )

        # Get Iron Paradise Gym for Arjun and Kabir
        iron_gym = Gym.objects.filter(slug='iron-paradise-gym').first()
        plan_iron_ann = MembershipPlan.objects.filter(gym=iron_gym, name='Elite Annual').first()
        plan_iron_bas = MembershipPlan.objects.filter(gym=iron_gym, name='Basic Monthly').first()

        # Member 2: Arjun Sharma (Active Annual subscription at Iron Paradise Gym)
        if iron_gym and plan_iron_ann:
            add_member_flow(
                email='arjun.sharma@gmail.com',
                full_name='Arjun Sharma',
                phone='+91 9090909090',
                dob='1995-10-12',
                gender='M',
                address='12, Keshavbaug Society, Vastrapur, Ahmedabad',
                gym=iron_gym,
                plan=plan_iron_ann,
                sub_status='active'
            )

        # Member 3: Priya Patel (Active Student subscription at Titan Fitness Club)
        add_member_flow(
            email='priya.patel@yahoo.com',
            full_name='Priya Patel',
            phone='+91 8080808080',
            dob='2002-04-20',
            gender='F',
            address='Room 201, Girls Hostel, Gujarat University Campus, Navrangpura',
            gym=titan_gym,
            plan=plan_titan_stud,
            sub_status='active'
        )

        # Member 4: Kabir Mehta (Expired Monthly subscription at Iron Paradise Gym)
        # We offset start_date back by 35 days, so a 30-day plan is now expired
        if iron_gym and plan_iron_bas:
            add_member_flow(
                email='kabir.mehta@gmail.com',
                full_name='Kabir Mehta',
                phone='+91 7070707070',
                dob='1993-01-08',
                gender='M',
                address='A/10, Shivalik Residency, Bodakdev, Ahmedabad',
                gym=iron_gym,
                plan=plan_iron_bas,
                sub_status='expired',
                offset_days=-35
            )

        # Member 5: Neha Shah (Active Standard subscription at Gold's Strength Gym)
        add_member_flow(
            email='neha.shah@outlook.com',
            full_name='Neha Shah',
            phone='+91 9191919191',
            dob='1997-08-30',
            gender='F',
            address='Block C-202, Dev Castle, Prahladnagar, Ahmedabad',
            gym=golds_gym,
            plan=plan_golds_std,
            sub_status='active'
        )

        self.style.SUCCESS('Additional database records successfully seeded!')
        self.stdout.write('Additional accounts seeded:')
        self.stdout.write('Staff Rajesh:  staff_titan@gymos.com / GymOS@1234')
        self.stdout.write('Staff Karan:   staff_golds@gymos.com / GymOS@1234')
        self.stdout.write('Member Arjun:  arjun.sharma@gmail.com / GymOS@1234')
        self.stdout.write('Member Priya:  priya.patel@yahoo.com / GymOS@1234')
        self.stdout.write('Member Kabir:  kabir.mehta@gmail.com / GymOS@1234 (Expired Subscription)')
        self.stdout.write('Member Neha:   neha.shah@outlook.com / GymOS@1234')
