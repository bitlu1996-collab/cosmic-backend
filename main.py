from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import swisseph as swe
from datetime import datetime

app = FastAPI()

# Configure CORS middleware
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure pyswisseph to use Lahiri Ayanamsa
swe.set_sid_mode(swe.SIDM_LAHIRI)

def get_rasi_name(degree):
    zodiac_signs = [
        "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
        "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    sign_index = int(degree / 30)
    return zodiac_signs[sign_index]

@app.get("/api/astrology/chart")
async def get_astrology_chart(
    year: int = Query(..., description="Year of birth"),
    month: int = Query(..., description="Month of birth"),
    day: int = Query(..., description="Day of birth"),
    hour: int = Query(..., description="Hour of birth (24-hour format)"),
    minute: int = Query(..., description="Minute of birth"),
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
):
    # Create a datetime object for the birth time in UTC
    birth_utc = datetime(year, month, day, hour, minute)

    # Calculate Julian Day number from UTC datetime
    jd_utc = swe.utc_to_jd(birth_utc.year, birth_utc.month, birth_utc.day,
                           birth_utc.hour, birth_utc.minute, 0, 1)[0]

    # Calculate Ascendant (Lagna)
    # The parameters are jd_utc, latitude, longitude, and a string for the house system.
    # For Lahiri Ayanamsa, we often use Placidus (P) house system, but for Ascendant calculation
    # the house system doesn't directly affect the Lagna degree itself, only the house cusps.
    # We'll use 'P' as a common default.
    asc_degree = swe.houses_ex(jd_utc, lat, lon, b'P')[0][0]
    lagna_sign = get_rasi_name(asc_degree)

    # Calculate Moon position
    # swe.calc_ut(jd_utc, planet_id, flags)
    # planet_id for Moon is swe.MOON
    # flags can be swe.FLG_SWIEPH (use Swiss Ephemeris) | swe.FLG_SPEED (calculate speed)
    moon_longitude = swe.calc_ut(jd_utc, swe.MOON, swe.FLG_SWIEPH)[0][0]
    moon_sign = get_rasi_name(moon_longitude)

    return {
        "lagna_sign": lagna_sign,
        "moon_sign": moon_sign,
    }

from fastapi import FastAPI, Query, Header, HTTPException

# ... (existing imports)

@app.get("/api/forecast")
async def get_forecast(
    year: int = Query(..., description="Year of birth"),
    month: int = Query(..., description="Month of birth"),
    day: int = Query(..., description="Day of birth"),
    x_api_key: str = Header(..., alias="X-API-Key"),
):
    if x_api_key != "CosmicElevenProductionKey2026":
        raise HTTPException(status_code=403, detail="Invalid API Key")

    # For demonstration, a static forecast based on birth month.
    # In a real application, this would involve complex astrological calculations.
    forecast_predictions = [
        {
            "month": 1,
            "icon": "weather-partly-cloudy",
            "prediction": "January ushers in a transformative period influenced by Mahadasha and Antardasha transitions. The aggressive stance of Mars, aspecting your seventh house, could ignite passions or conflicts in partnerships; navigate these with diplomacy and understanding. Concurrently, benevolent Jupiter's transit through your tenth house promises significant career growth, potential promotions, and public recognition. To ensure smooth transitions and harness these positive energies, chanting the Ganesha mantra daily is highly recommended, fostering clarity and removing obstacles."
        },
        {
            "month": 2,
            "icon": "weather-cloudy",
            "prediction": "February directs your energies towards profound self-reflection and inner healing, a journey amplified by Saturn's contemplative influence in your twelfth house. This period encourages solitude, spiritual introspection, and detachment from worldly distractions. Beware of the Venus-Rahu conjunction, which might cast illusions over financial decisions; exercise extreme caution with investments and avoid impulsive spending. Cultivating a daily meditation practice or adorning an amethyst gemstone can significantly enhance mental clarity and provide a shield against negative influences."
        },
        {
            "month": 3,
            "icon": "weather-sunny",
            "prediction": "March ignites a vibrant surge of creative energy and profound self-expression. The radiant Sun's transit through your fifth house will significantly enhance your vitality, boost confidence, and open avenues for artistic and intellectual pursuits. However, a challenging aspect from Ketu might compel a deeper reevaluation of your core desires and life path; embrace this introspection. To amplify positive energies, sharpen focus, and navigate creative blockages, consistent chanting of the Gayatri Mantra is advised."
        },
        {
            "month": 4,
            "icon": "home-account",
            "prediction": "April brings a strong emphasis on cultivating domestic harmony and strengthening family bonds. Mercury's favorable placement in your fourth house will facilitate seamless communication with loved ones, making it an ideal time for resolving disputes and embarking on home improvement projects. Be vigilant for potential misunderstandings or emotional turbulence due to a subtle influence from Rahu. Spending quality time in nature or wearing a natural pearl gemstone can profoundly foster emotional peace, stability, and familial cohesion."
        },
        {
            "month": 5,
            "icon": "currency-usd",
            "prediction": "May heralds a period of significant financial growth and burgeoning abundance. Jupiter's benevolent and expansive influence, continuing its transit through your second house, ensures a steady inflow of wealth and opens new avenues for savings and investments. However, practice prudence and avoid extravagance, as a minor lunar affliction could trigger unexpected expenses. To further enhance financial stability, attract prosperity, and mitigate unforeseen monetary challenges, offering water to the Sun (Surya Arghya) daily is highly auspicious."
        },
        {
            "month": 6,
            "icon": "account-group",
            "prediction": "June proves highly favorable for expanding social connections, networking, and strengthening existing relationships. Venus's harmonious transit through your third house promotes cordial interactions with siblings, close friends, and facilitates short, enjoyable travels. A minor Saturn aspect might introduce temporary delays or misunderstandings in communication, necessitating patience and clarity. Adorning an emerald gemstone can significantly improve your communication skills, enhance intellectual pursuits, and foster more meaningful social bonds."
        },
        {
            "month": 7,
            "icon": "briefcase",
            "prediction": "July is poised for significant career advancements and prominent public recognition. The powerful and assertive placement of Mars in your tenth house empowers you to take decisive charge, conquer professional milestones, and achieve remarkable success in your endeavors. Exercise caution regarding potential workplace politics or subtle manipulations under Rahu's influence. Reciting the Hanuman Chalisa daily can provide immense strength, protection, and courage, safeguarding your career path and propelling you towards your goals."
        },
        {
            "month": 8,
            "icon": "heart-pulse",
            "prediction": "August directs your attention towards personal well-being, holistic health, and continuous self-improvement. Mercury's positive aspect fosters mental clarity, enhances analytical abilities, and encourages the adoption of healthier lifestyle practices. A challenging transit from Ketu might bring latent health issues to the forefront for resolution and healing. Consistent practice of yoga and meditation, coupled with wearing a natural ruby gemstone, can significantly enhance vitality, boost self-confidence, and promote overall physical and mental well-being."
        },
        {
            "month": 9,
            "icon": "handshake",
            "prediction": "September emphasizes the strengthening of partnerships and fostering harmonious relationships, both personal and professional. Jupiter's benign influence in your seventh house will significantly strengthen existing bonds, resolve conflicts, and may introduce new, highly beneficial collaborations. Be mindful of potential ego clashes, as the Sun's strong position could lead to excessive assertiveness. Donating to charitable causes, especially on Thursdays, or adorning a yellow sapphire, can profoundly improve marital harmony and foster cooperative ventures."
        },
        {
            "month": 10,
            "icon": "finance",
            "prediction": "October brings a sharp focus to shared finances, joint ventures, and strategic investments. Venus's beneficial aspect can lead to unexpected gains from inherited wealth, partnerships, or speculative ventures. However, exercise prudence and strict discipline with expenditures, as a subtle Saturnian influence might impose temporary financial restrictions or delays. Consistent chanting of the Lakshmi Mantra, especially on Fridays, can powerfully attract wealth, enhance financial stability, and mitigate monetary challenges."
        },
        {
            "month": 11,
            "icon": "airplane",
            "prediction": "November is an auspicious period for extensive travel, pursuing higher education, and profound spiritual growth. Mars's dynamic placement in your ninth house encourages adventurous journeys, philosophical inquiries, and a quest for deeper knowledge. Rahu's unpredictable presence might bring unexpected opportunities for international travel or foreign connections. Visiting sacred places, engaging in spiritual retreats, or wearing a cat's eye gemstone (Vaidurya) can significantly enhance spiritual progress and provide protection during travels."
        },
        {
            "month": 12,
            "icon": "calendar-check",
            "prediction": "December marks a crucial period of introspection, consolidation, and meticulous preparation for new beginnings. Jupiter's concluding aspect brings auspicious closure to old cycles, allowing you to gracefully release the past and enthusiastically embrace future endeavors. Ketu's influence promotes detachment from worldly attachments, encouraging profound spiritual liberation and a redefinition of personal values. Performing a daily Shiva Puja or Maha Mrityunjaya Mantra chanting can bring immense peace, facilitate positive transformations, and bless your new ventures."
        }
    ]
    return {"forecastList": forecast_predictions}

