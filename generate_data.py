"""
Generate realistic enterprise spend data for testing
Creates ~2500 transactions with intentional duplicates and anomalies
"""

import random
import csv
from datetime import datetime, timedelta

# seed for reproducibility (remove if you want different data each time)
random.seed(42)

# realistic vendor names by category
VENDORS = {
    'IT Equipment': [
        'TechSupplies Co', 'DigitalEdge Systems', 'CompuWorld India',
        'SecureIT Solutions', 'NetGear Distributors', 'ByteForce Tech',
        'InfraTech Ltd', 'CloudHardware Inc'
    ],
    'Software': [
        'CloudServices Ltd', 'SaaSPro India', 'DevTools Corp',
        'LicenseHub', 'AppStream Solutions', 'CodeCraft Software'
    ],
    'Office Supplies': [
        'OfficeMax India', 'StationeryWorld', 'SupplyChain Depot',
        'PaperPlus Co', 'DeskEssentials'
    ],
    'Logistics': [
        'LogiTrans Pvt', 'FastFreight Services', 'CargoLink India',
        'SwiftMove Logistics', 'TransCargo Ltd'
    ],
    'Maintenance': [
        'FacilityPro', 'GreenClean Services', 'BuildCare Solutions',
        'MaintenancePlus', 'FixIt Services'
    ],
    'Printing': [
        'PrintHub', 'GraphicsPro India', 'QuickPrint Solutions',
        'DocuCenter'
    ],
    'Consulting': [
        'StrategyFirst Consulting', 'BizAdvisors LLP', 'McKinley Partners',
        'Deloitte India', 'PwC Advisory'
    ],
    'Marketing': [
        'AdWorld Media', 'BrandBoost Agency', 'DigitalReach Marketing',
        'CreativeEdge Studios'
    ],
    'Travel': [
        'CorporateTravel India', 'TripEase Services', 'FlyRight Travels',
        'BusinessJet Bookings'
    ],
    'Utilities': [
        'PowerGrid Services', 'AquaSupply Corp', 'TeleConnect Ltd',
        'NetServices Provider'
    ]
}

# typical amount ranges by category (min, max, typical)
AMOUNT_RANGES = {
    'IT Equipment': (15000, 150000, 55000),
    'Software': (25000, 200000, 85000),
    'Office Supplies': (3000, 35000, 12000),
    'Logistics': (8000, 80000, 28000),
    'Maintenance': (5000, 45000, 18000),
    'Printing': (2000, 25000, 8000),
    'Consulting': (50000, 500000, 150000),
    'Marketing': (20000, 250000, 75000),
    'Travel': (5000, 120000, 35000),
    'Utilities': (10000, 80000, 30000)
}

def generate_amount(category):
    """Generate realistic amount with some variance"""
    min_amt, max_amt, typical = AMOUNT_RANGES[category]

    # 70% of transactions cluster around typical value
    if random.random() < 0.7:
        variance = typical * 0.3
        amount = random.gauss(typical, variance)
    else:
        # rest spread across the range
        amount = random.uniform(min_amt, max_amt)

    # round to nearest 500
    amount = round(amount / 500) * 500
    return max(min_amt, min(max_amt, amount))

def generate_date(start_date, end_date):
    """Generate random date in range, weighted toward weekdays"""
    delta = end_date - start_date
    random_days = random.randint(0, delta.days)
    date = start_date + timedelta(days=random_days)

    # skip weekends 80% of the time (business transactions)
    if date.weekday() >= 5 and random.random() < 0.8:
        date = date - timedelta(days=date.weekday() - 4)

    return date

def main():
    # date range: Jan 2023 to Dec 2024 (2 years of data)
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 12, 31)

    transactions = []
    invoice_num = 1

    # generate base transactions (~2300)
    categories = list(VENDORS.keys())

    # weight categories by typical frequency
    category_weights = {
        'IT Equipment': 12,
        'Software': 8,
        'Office Supplies': 20,
        'Logistics': 15,
        'Maintenance': 12,
        'Printing': 10,
        'Consulting': 5,
        'Marketing': 6,
        'Travel': 8,
        'Utilities': 4
    }

    weighted_categories = []
    for cat, weight in category_weights.items():
        weighted_categories.extend([cat] * weight)

    print("Generating base transactions...")

    for _ in range(2300):
        category = random.choice(weighted_categories)
        vendor = random.choice(VENDORS[category])
        amount = generate_amount(category)
        date = generate_date(start_date, end_date)

        transactions.append({
            'invoice_id': f'INV{invoice_num:05d}',
            'vendor': vendor,
            'category': category,
            'amount': amount,
            'date': date.strftime('%Y-%m-%d')
        })
        invoice_num += 1

    # add intentional duplicates (~80 duplicates, ~3.5% rate)
    print("Adding duplicate transactions...")

    duplicate_sources = random.sample(transactions, 80)
    for src in duplicate_sources:
        dup = src.copy()
        dup['invoice_id'] = f'INV{invoice_num:05d}'
        transactions.append(dup)
        invoice_num += 1

    # add some near-duplicates with slight date differences (these won't be caught)
    for _ in range(30):
        src = random.choice(transactions[:2300])
        near_dup = src.copy()
        near_dup['invoice_id'] = f'INV{invoice_num:05d}'
        # shift date by 1-3 days
        orig_date = datetime.strptime(src['date'], '%Y-%m-%d')
        new_date = orig_date + timedelta(days=random.randint(1, 3))
        near_dup['date'] = new_date.strftime('%Y-%m-%d')
        transactions.append(near_dup)
        invoice_num += 1

    # add anomalies - unusually high transactions (~40 anomalies)
    print("Adding anomaly transactions...")

    for _ in range(40):
        category = random.choice(categories)
        vendor = random.choice(VENDORS[category])

        # anomaly: 3x to 8x the typical amount
        _, max_amt, typical = AMOUNT_RANGES[category]
        anomaly_amount = typical * random.uniform(3, 8)
        anomaly_amount = round(anomaly_amount / 1000) * 1000

        date = generate_date(start_date, end_date)

        transactions.append({
            'invoice_id': f'INV{invoice_num:05d}',
            'vendor': vendor,
            'category': category,
            'amount': int(anomaly_amount),
            'date': date.strftime('%Y-%m-%d')
        })
        invoice_num += 1

    # add some high-cost vendor patterns (same vendor consistently expensive)
    print("Adding expensive vendor patterns...")

    expensive_vendors = [
        ('PremiumTech Solutions', 'IT Equipment', 180000, 280000),
        ('EliteConsult Partners', 'Consulting', 400000, 650000),
        ('LuxuryTravel Corp', 'Travel', 90000, 180000),
    ]

    for vendor_name, category, min_amt, max_amt in expensive_vendors:
        # add 15-25 transactions from each expensive vendor
        for _ in range(random.randint(15, 25)):
            amount = random.randint(min_amt, max_amt)
            amount = round(amount / 1000) * 1000
            date = generate_date(start_date, end_date)

            transactions.append({
                'invoice_id': f'INV{invoice_num:05d}',
                'vendor': vendor_name,
                'category': category,
                'amount': amount,
                'date': date.strftime('%Y-%m-%d')
            })
            invoice_num += 1

    # shuffle to mix everything up
    random.shuffle(transactions)

    # reassign invoice IDs in order
    for i, txn in enumerate(transactions, 1):
        txn['invoice_id'] = f'INV{i:05d}'

    # write to CSV
    output_file = 'data/enterprise_spend.csv'

    print(f"Writing {len(transactions)} transactions to {output_file}...")

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['invoice_id', 'vendor', 'category', 'amount', 'date'])
        writer.writeheader()
        writer.writerows(transactions)

    # summary
    print(f"\n=== Dataset Generated ===")
    print(f"Total records: {len(transactions)}")
    print(f"Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    print(f"Categories: {len(categories)}")
    print(f"Unique vendors: {len(set(t['vendor'] for t in transactions))}")
    print(f"Intentional duplicates: ~80")
    print(f"Intentional anomalies: ~40")
    print(f"Expensive vendors: 3")

if __name__ == "__main__":
    main()
