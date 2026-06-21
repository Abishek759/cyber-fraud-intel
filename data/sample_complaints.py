from datetime import datetime, timedelta, timezone


def get_sample_complaints():
    now = datetime.now(tz=timezone.utc)

    return [
        # ── Ring 1: Gulf Job Scam ────────────────────────────────────────────
        {
            "id": "CMP001",
            "timestamp": (now - timedelta(minutes=22)).isoformat(),
            "victim_name": "Rajesh Kumar",
            "victim_phone": "9447123456",
            "district": "Thrissur",
            "fraud_type": "Job Scam",
            "amount_lost": 75000,
            "complaint_text": (
                "I received a WhatsApp message offering a driver job in Dubai with ₹80,000 monthly salary. "
                "The recruiter asked me to pay ₹75,000 as visa processing fee via UPI hrjobs@okaxis. "
                "Contact number was 9745123456. Website shown was www.gulfhire.co. "
                "After payment they blocked me on WhatsApp. I have lost all my savings."
            ),
        },
        {
            "id": "CMP002",
            "timestamp": (now - timedelta(hours=2, minutes=10)).isoformat(),
            "victim_name": "Suresh Menon",
            "victim_phone": "9447654321",
            "district": "Kozhikode",
            "fraud_type": "Job Scam",
            "amount_lost": 50000,
            "complaint_text": (
                "ഒരു Gulf company recruitment message WhatsApp-ൽ വന്നു. Saudi Arabia-ൽ security guard job. "
                "9745123456 എന്ന നമ്പറിൽ നിന്ന് call വന്നു, processing fee ആയി ₹50,000 "
                "hrjobs@okaxis UPI-ൽ transfer ചെയ്തു. ഇപ്പോൾ phone off ആണ്. "
                "Bank account 50200067891234 ആണ് അവർ initially share ചെയ്തത്."
            ),
        },
        {
            "id": "CMP003",
            "timestamp": (now - timedelta(minutes=41)).isoformat(),
            "victim_name": "Priya Nair",
            "victim_phone": "8089123456",
            "district": "Ernakulam",
            "fraud_type": "Job Scam",
            "amount_lost": 90000,
            "complaint_text": (
                "Received call from 9745123456 promising nursing job in Qatar hospital, ₹1.2 lakh per month. "
                "Paid ₹90,000 visa + medical fee to UPI hrjobs@okaxis. "
                "They also collected my bank account 50200098765432 HDFC for 'salary credit'. "
                "After payment no response. Total loss ₹90,000."
            ),
        },
        # ── Ring 2: KSEB Bill Scam ───────────────────────────────────────────
        {
            "id": "CMP004",
            "timestamp": (now - timedelta(minutes=47)).isoformat(),
            "victim_name": "Anitha Krishnan",
            "victim_phone": "9496123456",
            "district": "Kannur",
            "fraud_type": "Utility Scam",
            "amount_lost": 12000,
            "complaint_text": (
                "Got SMS saying KSEB will disconnect my electricity within 2 hours due to unpaid bill. "
                "I called the number in the SMS. The person asked me to pay ₹12,000 arrears "
                "via UPI quickpay@okaxis immediately. Bank account 50200012345678 IFSC SBIN0001234. "
                "After payment they sent a fake receipt."
            ),
        },
        {
            "id": "CMP005",
            "timestamp": (now - timedelta(hours=5, minutes=50)).isoformat(),
            "victim_name": "Mohammed Rashid",
            "victim_phone": "9447987654",
            "district": "Malappuram",
            "fraud_type": "Utility Scam",
            "amount_lost": 8500,
            "complaint_text": (
                "KSEB disconnection threat via automated call. They said pay ₹8,500 immediately. "
                "UPI quickpay@okaxis. Paid in panic. Realised it was fraud when I checked my actual KSEB app."
            ),
        },
        {
            "id": "CMP006",
            "timestamp": (now - timedelta(minutes=35)).isoformat(),
            "victim_name": "Lakshmi Devi",
            "victim_phone": "9495123456",
            "district": "Palakkad",
            "fraud_type": "Utility Scam",
            "amount_lost": 15000,
            "complaint_text": (
                "Fake KSEB customer care called and said my meter will be disconnected. "
                "Paid ₹15,000 to UPI quickpay@okaxis. "
                "They also took my bank account number 50200012345678 saying 'refund will come'. "
                "Total fraud ₹15,000."
            ),
        },
        # ── Isolated: Investment Scam ────────────────────────────────────────
        {
            "id": "CMP007",
            "timestamp": (now - timedelta(days=3, hours=5)).isoformat(),
            "victim_name": "Thomas George",
            "victim_phone": "9446123456",
            "district": "Kottayam",
            "fraud_type": "Investment Scam",
            "amount_lost": 200000,
            "complaint_text": (
                "A Telegram group 'Kerala Stock Masters' promised 40% monthly returns. "
                "Transferred ₹2,00,000 to account 12345678901234 IFSC ICIC0001234. "
                "Operator phone: 9876543210. Website stocks-pro.in. "
                "Cannot withdraw. Telegram admin blocked after transfer."
            ),
        },
    ]
