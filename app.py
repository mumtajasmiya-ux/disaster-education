import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime
import json

from database.database import (
    init_db, register_student, login_student, get_student_by_id,
    update_student_xp, add_badge, add_quiz_result, get_quiz_results_by_student,
    get_analytics_by_student, update_disaster_progress, update_simulation_score,
    get_leaderboard, add_chat_message, get_chat_history, get_db_connection,
    get_disaster_video, set_disaster_video
)

app = Flask(__name__)
app.secret_key = 'disaster_preparedness_secret_key_2026'

# Ensure database is initialized
init_db()

# Core Disaster Modules Data Content
DISASTERS = {
    'earthquake': {
        'name': 'Earthquake',
        'overview': 'An earthquake is the sudden, rapid shaking of the ground caused by the shifting of tectonic plates beneath the Earth\'s surface. These movements release massive amounts of energy in the form of seismic waves, which can collapse buildings, trigger landslides, and reshape the landscape.',
        'causes': 'Earthquakes occur along "fault lines" where tectonic plates meet. As plates push against each other, friction prevents them from sliding immediately, building up immense stress. When the stress overcomes the friction, the plates slip suddenly, causing the ground to shake.',
        'video_url': 'https://www.youtube.com/embed/dQw4w9WgXcQ', # Placeholder educational video link
        'svg_html': '''
            <svg viewBox="0 0 200 200" width="100%" height="100%">
                <defs>
                    <linearGradient id="sky" x1="0%" y1="0%" x2="0%" y2="100%">
                        <stop offset="0%" stop-color="#2c3e50" />
                        <stop offset="100%" stop-color="#34495e" />
                    </linearGradient>
                </defs>
                <!-- Ground and Crack Vector -->
                <rect width="200" height="200" fill="url(#sky)" />
                <path d="M 0,140 Q 50,130 100,140 T 200,130 L 200,200 L 0,200 Z" fill="#7f8c8d" />
                <path d="M 90,140 L 95,160 L 85,175 L 110,185 L 100,200" stroke="#2c3e50" stroke-width="4" fill="none" />
                <!-- Shaking House -->
                <g class="shake-house">
                    <rect x="40" y="80" width="50" height="50" fill="#e74c3c" rx="4" />
                    <polygon points="35,80 65,50 95,80" fill="#d35400" />
                    <rect x="55" y="100" width="20" height="30" fill="#f1c40f" />
                </g>
            </svg>
        ''',
        'dos': [
            'DROP down onto your hands and knees.',
            'COVER your head and neck under a sturdy table or desk.',
            'HOLD ON to your shelter until the shaking completely stops.',
            'Stay away from glass windows, mirrors, and hanging light fixtures.'
        ],
        'donts': [
            'Do NOT run outside while the ground is actively shaking.',
            'Do NOT use elevators under any circumstances.',
            'Do NOT stand in doorways; they do not protect you from falling debris.'
        ],
        'concepts': [
            {'icon': 'fa-circle-nodes', 'title': 'Fault Lines', 'subtitle': 'Tectonic plate boundaries', 'desc': 'Cracks in the Earth\'s crust where tectonic plates slide past each other. The friction causes stress buildup.'},
            {'icon': 'fa-gauge-high', 'title': 'Richter Scale', 'subtitle': 'Magnitude ratings scale', 'desc': 'A logarithmic scale from 1 to 10 measuring the seismic energy released. Each increase represents 32x more energy!'},
            {'icon': 'fa-wave-square', 'title': 'Seismograph', 'subtitle': 'Tremor recording device', 'desc': 'An instrument that detects and records earthquake vibrations, creating chart sheets called seismograms.'},
            {'icon': 'fa-users-viewfinder', 'title': 'Golden Rule', 'subtitle': 'Drop, Cover, Hold On', 'desc': 'The proven physical stance to minimize injury from falling debris during tremors.'}
        ],
        'scenarios': [
            {
                'title': 'The Tremor Begins',
                'description': 'You are studying inside a classroom when a loud rumbling starts and the floor begins shaking violently. Books start falling off shelves.',
                'options': [
                    {'text': 'Run out of the room towards the stairs immediately.', 'is_correct': False},
                    {'text': 'Drop down under your study desk and hold onto its legs.', 'is_correct': True},
                    {'text': 'Stand under a doorway to wait out the shaking.', 'is_correct': False}
                ],
                'explanation': 'Drop, Cover, and Hold On is the safest action. Running during active shaking causes falls and exposes you to falling objects.'
            },
            {
                'title': 'The Evacuation Phase',
                'description': 'The shaking has stopped. The emergency alarm is sounding, and teachers instruct you to evacuate the school building.',
                'options': [
                    {'text': 'Take the closest elevator to reach the exit quickly.', 'is_correct': False},
                    {'text': 'Stay inside the room under the table in case of aftershocks.', 'is_correct': False},
                    {'text': 'Walk calmly down the stairs and head to the designated open yard.', 'is_correct': True}
                ],
                'explanation': 'Elevators can lose power or malfunction during earthquakes. Stairs are the only safe evacuation route.'
            },
            {
                'title': 'Outside in Safety',
                'description': 'You successfully exit the school and reach the school yard. Other students are gathering around.',
                'options': [
                    {'text': 'Stand clear of buildings, power lines, and large trees.', 'is_correct': True},
                    {'text': 'Stand close to the concrete fences to block the wind.', 'is_correct': False},
                    {'text': 'Go back inside to retrieve your phone and schoolbag.', 'is_correct': False}
                ],
                'explanation': 'Aftershocks can trigger subsequent collapses of exterior walls, power cables, or trees. Stay in wide open spaces.'
            }
        ],
        'quiz': [
            {'question': 'What are the main plates that slide to cause earthquakes?', 'options': ['Tectonic plates', 'Atmospheric plates', 'Volcanic plates', 'Oceanic currents'], 'answer': 'Tectonic plates'},
            {'question': 'What instrument measures the vibrations of an earthquake?', 'options': ['Barometer', 'Thermometer', 'Seismograph', 'Anemometer'], 'answer': 'Seismograph'},
            {'question': 'What is the safest action to take when an earthquake starts?', 'options': ['Run outside', 'Take the elevator', 'Drop, Cover, and Hold On', 'Stand near a window'], 'answer': 'Drop, Cover, and Hold On'},
            {'question': 'Which scale measures the magnitude of an earthquake?', 'options': ['Richter Scale', 'Celsius Scale', 'Beaufort Scale', 'Fahrenheit Scale'], 'answer': 'Richter Scale'},
            {'question': 'Why should you avoid using elevators during an earthquake?', 'options': ['They move too slow', 'Power failure might trap you', 'The cables could rust', 'Lifts are reserved for teachers'], 'answer': 'Power failure might trap you'},
            {'question': 'What is a smaller earthquake that happens after the main shock?', 'options': ['Pre-shock', 'Tremble', 'Aftershock', 'Tectonic wave'], 'answer': 'Aftershock'},
            {'question': 'Where is the safest place to stand if you are already outside during tremors?', 'options': ['Under a power pole', 'Close to high-rise glass walls', 'In an open field clear of hazards', 'Under a large tree branch'], 'answer': 'In an open field clear of hazards'},
            {'question': 'What should you protect first during shaking?', 'options': ['Your backpack', 'Your head and neck', 'Your shoes', 'Your books'], 'answer': 'Your head and neck'},
            {'question': 'A magnitude 6 earthquake releases about how many times more energy than a magnitude 5?', 'options': ['2 times', '10 times', '32 times', '100 times'], 'answer': '32 times'},
            {'question': 'What should you do if you are in bed when an earthquake hits?', 'options': ['Hide under the bed immediately', 'Stay there and protect your head with a pillow', 'Jump out and run to the kitchen', 'Open windows to look out'], 'answer': 'Stay there and protect your head with a pillow'}
        ]
    },
    'flood': {
        'name': 'Flood',
        'overview': 'A flood is an overflow of water that submerges land that is usually dry. It is one of the most common natural hazards, capable of sweeping away cars, damaging houses, and contaminating clean drinking water supplies.',
        'causes': 'Floods are caused by intense, prolonged rainfall, storm surges from cyclones, rapid glacier melting, or failures of dams and embankments.',
        'video_url': 'https://www.youtube.com/embed/dQw4w9WgXcQ',
        'svg_html': '''
            <svg viewBox="0 0 200 200" width="100%" height="100%">
                <!-- Water waves Vector -->
                <rect width="200" height="200" fill="#1b9cfc" />
                <path d="M 0,100 C 50,70 150,130 200,100 L 200,200 L 0,200 Z" fill="#25ccf7" />
                <!-- House submerged -->
                <rect x="70" y="80" width="60" height="60" fill="#f8c291" rx="4" />
                <polygon points="60,80 100,45 140,80" fill="#e55039" />
                <rect x="90" y="110" width="20" height="30" fill="#38ada9" />
            </svg>
        ''',
        'dos': [
            'Move immediately to higher ground.',
            'Keep emergency numbers and Go-Bags accessible.',
            'Turn off main electricity breakers if water enters your house.',
            'Drink only boiled or bottled clean water.'
        ],
        'donts': [
            'Do NOT walk, swim, or drive through flowing water.',
            'Do NOT touch electrical equipment while wet or standing in water.',
            'Do NOT eat food that has come into contact with floodwaters.'
        ],
        'concepts': [
            {'icon': 'fa-cloud-showers-water', 'title': 'Flash Floods', 'subtitle': 'Rapid rising inundations', 'desc': 'Sudden floods that develop in under 6 hours, usually caused by heavy cloudburst rainfalls.'},
            {'icon': 'fa-map-location-dot', 'title': 'High Ground', 'subtitle': 'Safe elevation targets', 'desc': 'Pre-mapped elevations above the historical flood plains where cadets gather.'},
            {'icon': 'fa-biohazard', 'title': 'Contamination', 'subtitle': 'Waterborne diseases risks', 'desc': 'Floodwaters carry mud, raw sewage, and chemicals. Boiling drinking water is vital.'},
            {'icon': 'fa-briefcase', 'title': 'Go-Bag Pack', 'subtitle': 'Essential survival tools', 'desc': 'A portable kit with fresh water, dry biscuits, whistles, radios, and flashlights.'}
        ],
        'scenarios': [
            {
                'title': 'The Water Rises',
                'description': 'Heavy storm rains have been pouring for hours. Water starts flowing into your residential street, quickly rising up to your porch.',
                'options': [
                    {'text': 'Walk down the street to see where the water is coming from.', 'is_correct': False},
                    {'text': 'Move to the highest room or rooftop of your house and call for help.', 'is_correct': True},
                    {'text': 'Go to the basement to secure storage foods.', 'is_correct': False}
                ],
                'explanation': 'Basements are dangerous drowning hazards during floods. Moving high and staying visible is the safest action.'
            },
            {
                'title': 'Rescue is Near',
                'description': 'A rescue boat is moving down your street. The currents in the street are fast-moving.',
                'options': [
                    {'text': 'Jump in the water and swim towards the boat.', 'is_correct': False},
                    {'text': 'Signal the rescuers using a brightly colored cloth or whistle and stay put.', 'is_correct': True},
                    {'text': 'Go inside and lock all doors to wait it out.', 'is_correct': False}
                ],
                'explanation': 'Never enter fast-flowing floodwaters; even shallow currents can sweep you away. Signal rescue teams from high ground.'
            },
            {
                'title': 'Aftermath Hygiene',
                'description': 'The floodwaters have receded, but utilities are still cut off. You are extremely thirsty.',
                'options': [
                    {'text': 'Drink tap water directly as the flood is gone.', 'is_correct': False},
                    {'text': 'Drink only bottled water or tap water that has been thoroughly boiled.', 'is_correct': True},
                    {'text': 'Filter tap water through a clean cotton cloth and drink.', 'is_correct': False}
                ],
                'explanation': 'Receded floods leave water systems contaminated. Only boiled or sealed bottled water is safe to consume.'
            }
        ],
        'quiz': [
            {'question': 'What depth of fast-flowing water is enough to sweep away an adult?', 'options': ['6 inches (15 cm)', '2 feet (60 cm)', '5 feet (150 cm)', '10 feet (3m)'], 'answer': '6 inches (15 cm)'},
            {'question': 'What type of flood develops rapidly in under 6 hours?', 'options': ['River flood', 'Coastal flood', 'Flash flood', 'Glacier melt'], 'answer': 'Flash flood'},
            {'question': 'What is the main danger of drinking tap water after a flood?', 'options': ['It tastes muddy', 'It is warm', 'Disease contamination', 'It has high chlorine'], 'answer': 'Disease contamination'},
            {'question': 'What should you do to electrical appliances if your home is flooding?', 'options': ['Turn off the main breaker switches', 'Turn them on to dry them', 'Plug them into high sockets', 'Cover them with plastic bags'], 'answer': 'Turn off the main breaker switches'},
            {'question': 'Why is driving through floodwaters highly dangerous?', 'options': ['The car tires might get muddy', 'Two feet of water can float most cars', 'The car windows will steam up', 'Gas stations will be closed'], 'answer': 'Two feet of water can float most cars'},
            {'question': 'Where should you go if your house is flooding and you cannot evacuate?', 'options': ['The basement', 'The garage', 'The roof or upper floors', 'Under the stairs'], 'answer': 'The roof or upper floors'},
            {'question': 'Which items should be inside an emergency Go-Bag?', 'options': ['Video games and snacks', 'Flashlight, whistle, bottled water, first aid', 'Textbooks and toys', 'Pillows and clothes hangers'], 'answer': 'Flashlight, whistle, bottled water, first aid'},
            {'question': 'What causes waterborne diseases during floods?', 'options': ['Clean rain mixing with soil', 'Sewage and contaminants mixing with water supplies', 'Warm wind currents', 'Lack of sunlight'], 'answer': 'Sewage and contaminants mixing with water supplies'},
            {'question': 'What is a protective wall built along rivers to prevent flooding called?', 'options': ['Dam', 'Levee or Embankment', 'Bridge', 'Toll gate'], 'answer': 'Levee or Embankment'},
            {'question': 'What should you do if you encounter a flooded road while walking?', 'options': ['Wade through carefully', 'Turn around and find another route', 'Run across quickly', 'Try to swim across'], 'answer': 'Turn around and find another route'}
        ]
    },
    'fire': {
        'name': 'Fire Accident',
        'overview': 'Fire accidents can occur due to electrical short circuits, gas leaks, or negligence. Forest wildfires can also spread rapidly due to dry winds, threatening homes and ecosystems.',
        'causes': 'Fires require fuel, heat, and oxygen. Common causes include electrical overloading, cooking accidents, unattended candles, and forest dry lightning.',
        'video_url': 'https://www.youtube.com/embed/dQw4w9WgXcQ',
        'svg_html': '''
            <svg viewBox="0 0 200 200" width="100%" height="100%">
                <rect width="200" height="200" fill="#2d3436" />
                <!-- Flames Vector -->
                <path d="M 50,150 Q 80,40 100,120 Q 120,50 150,150 Z" fill="#ff7675" />
                <path d="M 70,150 Q 90,80 100,130 Q 110,90 130,150 Z" fill="#fdcb6e" />
            </svg>
        ''',
        'dos': [
            'Crawl low under smoke to stay below toxic gases.',
            'Know your escape routes and emergency assembly points.',
            'If your clothes catch fire, STOP, DROP, and ROLL.',
            'Use the P.A.S.S. technique for fire extinguishers.'
        ],
        'donts': [
            'Do NOT open doors that feel hot to the touch.',
            'Do NOT use elevators; they can become chimneys for smoke.',
            'Do NOT hide in closets or under beds; firefighters must find you.'
        ],
        'concepts': [
            {'icon': 'fa-triangle-exclamation', 'title': 'Fire Triangle', 'subtitle': 'Three elements of fire', 'desc': 'Oxygen, Heat, and Fuel. Remove any one to extinguish the chemical reaction.'},
            {'icon': 'fa-person-falling-burst', 'title': 'Stop, Drop, Roll', 'subtitle': 'Clothing fire control', 'desc': 'Do not run if clothes catch fire. Stop, drop to the ground, and roll to smother the flames.'},
            {'icon': 'fa-person-shelter', 'title': 'Crawl Low', 'subtitle': 'Smoke inhalation safety', 'desc': 'Cooler, cleaner air sits near the floor because toxic smoke rises.'},
            {'icon': 'fa-fire-extinguisher', 'title': 'PASS Rule', 'subtitle': 'Extinguisher checklist', 'desc': 'Pull the pin, Aim at the base of fire, Squeeze handle, Sweep side to side.'}
        ],
        'scenarios': [
            {
                'title': 'Smoke in the Hallway',
                'description': 'A smoke alarm sounds in your school hallway. You open the classroom door slightly and see thick black smoke filling the upper hallway.',
                'options': [
                    {'text': 'Stand upright and run down the hall to the nearest exit.', 'is_correct': False},
                    {'text': 'Get down on your hands and knees and crawl under the smoke towards the exit.', 'is_correct': True},
                    {'text': 'Hide in the closet to block the smoke.', 'is_correct': False}
                ],
                'explanation': 'Smoke rises, and toxic fumes are lethal. Crawling low keeps you in the pocket of clean, breathable air.'
            },
            {
                'title': 'The Hot Door Handle',
                'description': 'You reach an emergency exit door, but when you touch the handle with the back of your hand, it feels extremely hot.',
                'options': [
                    {'text': 'Open the door quickly to see if the fire is right outside.', 'is_correct': False},
                    {'text': 'Do NOT open the door. Turn around and search for an alternate exit.', 'is_correct': True},
                    {'text': 'Kick the door open to escape.', 'is_correct': False}
                ],
                'explanation': 'A hot handle indicates fire is active on the other side. Opening it will cause a backdraft or expose you to severe flames.'
            },
            {
                'title': 'Extinguishing Small Fires',
                'description': 'A small paper trash can catches fire in the lab. A fire extinguisher is mounted on the wall nearby.',
                'options': [
                    {'text': 'Use the P.A.S.S. method to spray the extinguisher at the base of the fire.', 'is_correct': True},
                    {'text': 'Pour oil on it to smother it.', 'is_correct': False},
                    {'text': 'Aim the extinguisher at the top of the flames to cool them.', 'is_correct': False}
                ],
                'explanation': 'Extinguishers must be aimed at the base of the fire (the fuel source) using the PASS steps: Pull, Aim, Squeeze, Sweep.'
            }
        ],
        'quiz': [
            {'question': 'What three elements form the Fire Triangle?', 'options': ['Fuel, Oxygen, Heat', 'Smoke, Fuel, Ash', 'Wood, Match, Air', 'Carbon dioxide, Nitrogen, Fuel'], 'answer': 'Fuel, Oxygen, Heat'},
            {'question': 'Why should you crawl low under smoke during a fire evacuation?', 'options': ['To move faster', 'Smoke and toxic gases rise', 'To avoid being seen', 'To keep your shoes clean'], 'answer': 'Smoke and toxic gases rise'},
            {'question': 'What does the P.A.S.S. acronym stand for when using an extinguisher?', 'options': ['Pull, Aim, Squeeze, Sweep', 'Push, Align, Squeeze, Spray', 'Pull, Arm, Spray, Stop', 'Pass, Aim, Stop, Secure'], 'answer': 'Pull, Aim, Squeeze, Sweep'},
            {'question': 'What action should you take if your clothes catch fire?', 'options': ['Run fast to cool them', 'Stop, Drop, and Roll', 'Cover with cardboard', 'Pour sand on yourself'], 'answer': 'Stop, Drop, and Roll'},
            {'question': 'Why should you touch door handles with the back of your hand during a fire?', 'options': ['It is easier to grip', 'To test for heat without burning your palm', 'For better balance', 'To prevent fingerprints'], 'answer': 'To test for heat without burning your palm'},
            {'question': 'What number should you dial for the Fire Department?', 'options': ['100', '101', '102', '108'], 'answer': '101'},
            {'question': 'Where is the safest place to head during a school fire evacuation?', 'options': ['The restroom', 'The basement', 'The designated assembly area', 'Under the classroom tables'], 'answer': 'The designated assembly area'},
            {'question': 'What is the primary cause of death in fire accidents?', 'options': ['Heat burns', 'Smoke inhalation', 'Falling ceilings', 'Water spray shocks'], 'answer': 'Smoke inhalation'},
            {'question': 'Can you use water to extinguish an electrical fire?', 'options': ['Yes, water cools the electricity', 'No, water conducts electricity and can shock you', 'Only if the voltage is low', 'Yes, if mixed with salt'], 'answer': 'No, water conducts electricity and can shock you'},
            {'question': 'How often should schools hold fire drills?', 'options': ['Once a decade', 'Regularly to practice calm evacuation paths', 'Only when fires occur', 'Once a year on holidays'], 'answer': 'Regularly to practice calm evacuation paths'}
        ]
    },
    'cyclone': {
        'name': 'Cyclone',
        'overview': 'Cyclones are powerful rotating storms with high winds and heavy torrential rains. They form over warm ocean waters and can cause severe damage when they crash into coastlines.',
        'causes': 'Cyclones develop when warm, moist ocean air rises rapidly, creating a low-pressure area below. Surrounding winds rotate into the low pressure, driven by the Earth\'s rotation, creating a massive spinning storm vortex.',
        'video_url': 'https://www.youtube.com/embed/dQw4w9WgXcQ',
        'svg_html': '''
            <svg viewBox="0 0 200 200" width="100%" height="100%">
                <rect width="200" height="200" fill="#4b6584" />
                <!-- Spiral Storm Vector -->
                <path d="M 100,100 A 30,30 0 1,1 100,40 A 50,50 0 1,1 100,20" fill="none" stroke="#dff9fb" stroke-width="8" stroke-linecap="round" />
                <path d="M 100,100 A 40,40 0 1,0 100,160 A 60,60 0 1,0 100,180" fill="none" stroke="#a5b1c2" stroke-width="6" stroke-linecap="round" />
            </svg>
        ''',
        'dos': [
            'Secure loose household items outdoors.',
            'Keep shutters closed and windows locked.',
            'Store emergency water and food supplies.',
            'Listen to weather broadcasts on local radio.'
        ],
        'donts': [
            'Do NOT venture outside during the calm "eye" of the storm.',
            'Do NOT touch loose or hanging electrical lines.',
            'Do NOT shelter near sea walls or weak structures.'
        ],
        'concepts': [
            {'icon': 'fa-eye', 'title': 'Eye of Storm', 'subtitle': 'Calm center of cyclone', 'desc': 'The circular, deceptively calm center of the storm. High winds resume suddenly when the eye passes.'},
            {'icon': 'fa-tornado', 'title': 'Storm Surge', 'subtitle': 'Severe coastal rising tides', 'desc': 'Huge ocean waves pushed ashore by the strong winds, causing major coastal flooding.'},
            {'icon': 'fa-wind', 'title': 'Wind Velocities', 'subtitle': 'Storm intensity category', 'desc': 'Storms are categorized (1 to 5) based on continuous wind speeds.'},
            {'icon': 'fa-radio', 'title': 'Radio Alerts', 'subtitle': 'Offline warnings tracker', 'desc': 'Battery powered radios are crucial when power grids go down.'}
        ],
        'scenarios': [
            {
                'title': 'Securing the Yard',
                'description': 'A cyclone warning has been issued, and winds are starting to pick up. Your backyard contains bicycles, plastic chairs, and metal trash bins.',
                'options': [
                    {'text': 'Leave them out as they are heavy enough.', 'is_correct': False},
                    {'text': 'Bring all loose outdoor items indoors or lock them in the garage.', 'is_correct': True},
                    {'text': 'Cover them with a light plastic canvas.', 'is_correct': False}
                ],
                'explanation': 'High winds transform loose backyard items into dangerous flying projectiles. Secure them indoors.'
            },
            {
                'title': 'The Eye of the Storm',
                'description': 'Suddenly, the violent winds stop completely. The sky clears, and everything goes quiet. You remember the cyclone is still active.',
                'options': [
                    {'text': 'Stay indoors. The calm is the "eye", and severe winds will return from the opposite direction.', 'is_correct': True},
                    {'text': 'Go outside to play in the yard and inspect damages.', 'is_correct': False},
                    {'text': 'Pack your things and drive to another city.', 'is_correct': False}
                ],
                'explanation': 'The eye is only the center of the storm. The second half of the cyclone eyewall will hit shortly with equal force.'
            },
            {
                'title': 'Post-Storm Electrocution',
                'description': 'The cyclone has passed. You step outside and notice a snapped power cable dangling over your metal gate.',
                'options': [
                    {'text': 'Use a wooden stick to lift the wire off the gate.', 'is_correct': False},
                    {'text': 'Stay clear and call the power company or emergency services immediately.', 'is_correct': True},
                    {'text': 'Touch the wire quickly to check if it has power.', 'is_correct': False}
                ],
                'explanation': 'Fallen power lines are active electrocution hazards. Never approach or try to move them.'
            }
        ],
        'quiz': [
            {'question': 'What is the calm center of a cyclone called?', 'options': ['The core', 'The vortex', 'The eye', 'The ring'], 'answer': 'The eye'},
            {'question': 'Where do cyclones form?', 'options': ['Over warm ocean waters', 'In dry mountain valleys', 'Over cold snow fields', 'In high altitude deserts'], 'answer': 'Over warm ocean waters'},
            {'question': 'What is a storm surge?', 'options': ['Heavy rainfall in cities', 'Rising sea levels pushed ashore by strong winds', 'Sudden lightning strikes', 'High wind vortexes in forests'], 'answer': 'Rising sea levels pushed ashore by strong winds'},
            {'question': 'Which scale rates cyclone intensities?', 'options': ['Richter scale', 'Fujian scale', 'Saffir-Simpson or Category scale', 'Mohs scale'], 'answer': 'Saffir-Simpson or Category scale'},
            {'question': 'Why should you keep a battery-operated radio during storms?', 'options': ['To play music games', 'To receive emergency weather alerts if power fails', 'To call the police directly', 'To measure wind speed'], 'answer': 'To receive emergency weather alerts if power fails'},
            {'question': 'What are the wind speeds of a Category 5 cyclone?', 'options': ['Under 50 km/h', 'Between 100-150 km/h', 'Over 250 km/h', 'Precisely zero'], 'answer': 'Over 250 km/h'},
            {'question': 'What is the primary hazard of approaching sea walls during cyclones?', 'options': ['High sand spray', 'Massive storm surge wave impacts', 'Sunburns', 'Cold winds'], 'answer': 'Massive storm surge wave impacts'},
            {'question': 'What should you do to windows before a cyclone hits?', 'options': ['Leave them wide open', 'Tape them and lock the shutters securely', 'Remove them from frames', 'Paint them white'], 'answer': 'Tape them and lock the shutters securely'},
            {'question': 'Which spinning direction do cyclones rotate in the Southern Hemisphere?', 'options': ['Clockwise', 'Counter-clockwise', 'Up and down', 'They do not spin'], 'answer': 'Clockwise'},
            {'question': 'What should you prepare in your home before a cyclone landfall?', 'options': ['Emergency supply kits, drinking water, flashlights', 'Garden tools', 'Board games', 'Fire logs'], 'answer': 'Emergency supply kits, drinking water, flashlights'}
        ]
    },
    'tsunami': {
        'name': 'Tsunami',
        'overview': 'A tsunami is a series of giant ocean waves caused by earthquakes or underwater volcanic eruptions. These waves can travel across entire oceans at commercial jet speeds, flooding shorelines with immense force.',
        'causes': 'Most tsunamis are triggered by underwater earthquakes at tectonic subduction zones, displacing massive columns of ocean water.',
        'video_url': 'https://www.youtube.com/embed/dQw4w9WgXcQ',
        'svg_html': '''
            <svg viewBox="0 0 200 200" width="100%" height="100%">
                <rect width="200" height="200" fill="#1B1464" />
                <!-- Giant wave vector -->
                <path d="M 0,200 Q 80,180 120,80 Q 150,30 200,10 L 200,200 Z" fill="#0652DD" />
                <path d="M 0,200 Q 90,190 130,120 Q 160,70 200,50 L 200,200 Z" fill="#1289A7" />
            </svg>
        ''',
        'dos': [
            'Move immediately inland and uphill.',
            'Pay attention to rapid ocean tide drawbacks.',
            'Wait for official all-clear signals before returning.',
            'Help neighbors who require mobility support.'
        ],
        'donts': [
            'Do NOT go to the shore to watch a tsunami.',
            'Do NOT return to low-lying coastal areas after the first wave.',
            'Do NOT ignore earthquake warnings if near the beach.'
        ],
        'concepts': [
            {'icon': 'fa-water', 'title': 'Ocean Drawback', 'subtitle': 'Rapid shore water recession', 'desc': 'A sudden, severe retreat of coastal sea waters, exposing fish and sea bed. This is nature\'s final tsunami warning!'},
            {'icon': 'fa-wave-square', 'title': 'Wave Train', 'subtitle': 'Series of ocean waves', 'desc': 'Tsunamis are a series of waves, often minutes to hours apart. The first wave is rarely the largest.'},
            {'icon': 'fa-plane-departure', 'title': 'Jet Speeds', 'subtitle': 'Deep water travel rate', 'desc': 'In deep oceans, tsunami waves travel at speeds exceeding 800 km/h (500 mph)!' },
            {'icon': 'fa-mountain', 'title': 'High Altitude', 'subtitle': 'Topographic safety targets', 'desc': 'Find locations at least 100 feet (30m) above sea level or 2 miles (3 km) inland.'}
        ],
        'scenarios': [
            {
                'title': 'The Coast Shakes',
                'description': 'You are standing on a sandy beach when a strong earthquake shakes the shore. Ground shaking lasts for almost a minute.',
                'options': [
                    {'text': 'Stay on the beach to build sandcastles.', 'is_correct': False},
                    {'text': 'Head inland and uphill immediately, without waiting for warning sirens.', 'is_correct': True},
                    {'text': 'Walk towards the water to see if the tide changes.', 'is_correct': False}
                ],
                'explanation': 'Earthquakes near coastlines are immediate indicators of potential tsunamis. Head to high ground immediately.'
            },
            {
                'title': 'Receding Shore Waters',
                'description': 'You look at the ocean and notice the water has receded rapidly, exposing coral reefs and flopping fish on the dry sea bed.',
                'options': [
                    {'text': 'Walk onto the dry sea bed to collect shells and fish.', 'is_correct': False},
                    {'text': 'Evacuate to high ground immediately. A massive wave is incoming.', 'is_correct': True},
                    {'text': 'Take photos and post them online.', 'is_correct': False}
                ],
                'explanation': 'Ocean drawback is a clear warning sign of a tsunami wave train. Run uphill immediately.'
            },
            {
                'title': 'The First Wave Passes',
                'description': 'A tsunami wave hits the coastline, flooding the lower streets. The water starts to recede back into the ocean, revealing ruined buildings.',
                'options': [
                    {'text': 'Go down to search for survivors immediately.', 'is_correct': False},
                    {'text': 'Stay at your high-altitude location. More waves are likely on the way.', 'is_correct': True},
                    {'text': 'Swim in the flooded streets to rescue floating items.', 'is_correct': False}
                ],
                'explanation': 'Tsunamis consist of a "wave train". Subsequent waves can be larger and strike hours later. Stay in high safety zones.'
            }
        ],
        'quiz': [
            {'question': 'What does the word "Tsunami" mean in Japanese?', 'options': ['Giant wave', 'Harbor wave', 'Earthquake storm', 'Ocean wind'], 'answer': 'Harbor wave'},
            {'question': 'What is the primary cause of tsunamis?', 'options': ['Underwater earthquakes or volcanic shifts', 'High wind cyclones', 'Heavy rain storms', 'Global warming tides'], 'answer': 'Underwater earthquakes or volcanic shifts'},
            {'question': 'What is ocean drawback?', 'options': ['Normal tide behavior', 'Ocean water retreating rapidly before a wave strikes', 'A coral reef disease', 'Deep sea currents'], 'answer': 'Ocean water retreating rapidly before a wave strikes'},
            {'question': 'How fast can tsunami waves travel in deep water?', 'options': ['10 km/h', '50 km/h', 'Over 800 km/h (500 mph)', 'Speed of light'], 'answer': 'Over 800 km/h (500 mph)'},
            {'question': 'What is a wave train?', 'options': ['A series of tsunami waves spaced minutes to hours apart', 'An underwater high-speed train', 'Heavy rain waves', 'A grid pattern of ships'], 'answer': 'A series of tsunami waves spaced minutes to hours apart'},
            {'question': 'Which wave in a tsunami is usually the largest?', 'options': ['Always the first one', 'Always the last one', 'The first wave is rarely the largest; later waves are often bigger', 'They are all equal'], 'answer': 'The first wave is rarely the largest; later waves are often bigger'},
            {'question': 'Where is the safest place to seek refuge from a tsunami?', 'options': ['A concrete beach shelter', 'A boat tied at the dock', 'Inland and uphill (100 feet high or 2 miles in)', 'Under a bridge'], 'answer': 'Inland and uphill (100 feet high or 2 miles in)'},
            {'question': 'What should you do if you hear a tsunami warning while on a boat in deep ocean water?', 'options': ['Head back to the harbor immediately', 'Stay in deep water; tsunamis are harmless in deep oceans', 'Jump in the water to dive', 'Drop anchor near the shore'], 'answer': 'Stay in deep water; tsunamis are harmless in deep oceans'},
            {'question': 'Can a tsunami wave be prevented?', 'options': ['Yes, by building barriers', 'No, they are natural tectonic events; evacuation is the only shield', 'Yes, by ocean explosives', 'Only during low tide'], 'answer': 'No, they are natural tectonic events; evacuation is the only shield'},
            {'question': 'What indicator warns you of a tsunami if technology alerts fail?', 'options': ['A sudden drop in temperature', 'A strong coastal earthquake followed by receding ocean water', 'Strong lightning storms', 'A flock of seagulls flying inland'], 'answer': 'A strong coastal earthquake followed by receding ocean water'}
        ]
    }
}

def get_disaster_key(name):
    if not name:
        return ''
    normalized = name.strip().lower()
    if normalized in DISASTERS:
        return normalized
    for key, disaster in DISASTERS.items():
        disaster_name = disaster['name'].strip().lower()
        if disaster_name == normalized:
            return key
        if disaster_name.replace(' ', '') == normalized.replace(' ', ''):
            return key
    return normalized

# Bot Answers Dictionary for keyword match
BOT_DATABASE = {
    'earthquake': 'During an EARTHQUAKE, follow the Drop, Cover, and Hold On rule: \n- <b>DROP</b> down onto your hands and knees. This protects you from falling.\n- <b>COVER</b> your head and neck under a sturdy table or desk.\n- <b>HOLD ON</b> to your shelter until shaking stops.\n- Stay clear of glass windows and doors. Do NOT use elevators.',
    'flood': 'In case of a FLOOD, prioritize evacuation: \n- Move to <b>high ground</b> immediately.\n- <b>Avoid walking or driving through moving waters</b> (just 6 inches of water can sweep you away).\n- Turn off your home\'s main electric breaker if flooding is imminent.\n- Drink only boiled or sealed bottled water to avoid contamination.',
    'fire': 'During a FIRE accident: \n- <b>Crawl low under smoke</b> where the air is cooler and cleaner.\n- If your clothes catch fire, remember: <b>Stop, Drop, and Roll</b>.\n- Use the <b>P.A.S.S. method</b> for extinguishers: Pull pin, Aim at fire base, Squeeze handle, Sweep side-to-side.\n- Never touch door handles with your palm; use the back of your hand to test for heat.',
    'cyclone': 'For CYCLONES or severe storms: \n- Stay indoors in a secure, central room.\n- Keep windows and shutters locked tight.\n- Prepare emergency kits (flashlight, radio, food, fresh water).\n- Do NOT go outside during the calm "eye" of the storm, as high winds return suddenly.',
    'tsunami': 'During a TSUNAMI warning: \n- If you feel an earthquake on the coast or notice the <b>ocean water recede rapidly</b>, run inland or uphill immediately!\n- Head to areas at least <b>100 feet above sea level</b> or 2 miles inland.\n- Do NOT go to the shore to watch the waves.\n- Wait for official all-clear announcements before returning.',
    'contact': 'Emergency Numbers to call: \n- <b>112</b>: National Emergency Hotline\n- <b>101</b>: Fire Rescue services\n- <b>102 / 108</b>: Medical Ambulance\n- <b>100</b>: Police Patrol',
    'preparedness': 'A cadet\'s Preparedness Rating increases when they review disaster files, pass simulations, and score well on MCQ quizzes. Aim to complete all 5 modules (Earthquake, Flood, Fire, Cyclone, Tsunami) to reach 100% Preparedness!'
}

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'student_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Auth Controllers
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        student = login_student(username, password)
        if student:
            session['student_id'] = student['id']
            session['student_name'] = student['name']
            flash('Signed in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username')
    password = request.form.get('password')
    name = request.form.get('name')
    grade = request.form.get('grade')
    avatar = request.form.get('avatar', 'avatar1.png')

    student_id = register_student(username, password, name, grade, avatar)
    if student_id:
        flash('Account created successfully! Please sign in.', 'success')
    else:
        flash('Username already exists.', 'error')
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Core Dashboard Controller
@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    student = get_student_by_id(session['student_id'])
    analytics = get_analytics_by_student(session['student_id'])
    leaderboard = get_leaderboard(10)
    
    # Safely load badges list
    badges = json.loads(student['badges']) if student['badges'] else []
    
    return render_template(
        'dashboard.html',
        student=student,
        analytics=analytics,
        leaderboard=leaderboard,
        badges=badges
    )

# Disaster Module Controllers
@app.route('/disasters')
@login_required
def disasters_list():
    student = get_student_by_id(session['student_id'])
    analytics = get_analytics_by_student(session['student_id'])
    return render_template('disasters.html', student=student, analytics=analytics)

@app.route('/disasters/<name>')
@login_required
def disaster_detail(name):
    # Redirect straight to exploration phase
    return redirect(url_for('disaster_exploration', name=name))

@app.route('/disasters/<name>/exploration')
@login_required
def disaster_exploration(name):
    disaster_key = get_disaster_key(name)
    if disaster_key not in DISASTERS:
        flash('Disaster module not found.', 'error')
        return redirect(url_for('dashboard'))
        
    student = get_student_by_id(session['student_id'])
    
    # Get custom video URL from database if it exists
    disaster_data = DISASTERS[disaster_key].copy()
    custom_video_url = get_disaster_video(disaster_key)
    if custom_video_url:
        disaster_data['video_url'] = custom_video_url
        
    return render_template('exploration.html', disaster=disaster_data, student=student, disaster_key=disaster_key)

@app.route('/disasters/<name>/development')
@login_required
def disaster_development(name):
    disaster_key = get_disaster_key(name)
    if disaster_key not in DISASTERS:
        flash('Disaster module not found.', 'error')
        return redirect(url_for('dashboard'))
        
    student = get_student_by_id(session['student_id'])
    return render_template('development.html', disaster=DISASTERS[disaster_key], student=student, disaster_key=disaster_key)

@app.route('/disasters/<name>/simulation')
@login_required
def disaster_simulation(name):
    disaster_key = get_disaster_key(name)
    if disaster_key not in DISASTERS:
        flash('Disaster module not found.', 'error')
        return redirect(url_for('dashboard'))
        
    # Serialize scenarios to pass to JS
    disaster_data = DISASTERS[disaster_key].copy()
    disaster_data['scenarios_json'] = json.dumps(disaster_data['scenarios'])
    
    student = get_student_by_id(session['student_id'])
    return render_template('simulation.html', disaster=disaster_data, student=student, disaster_key=disaster_key)

@app.route('/disasters/<name>/quiz')
@login_required
def disaster_quiz(name):
    disaster_key = get_disaster_key(name)
    if disaster_key not in DISASTERS:
        flash('Disaster module not found.', 'error')
        return redirect(url_for('dashboard'))
        
    student = get_student_by_id(session['student_id'])
    return render_template('quiz.html', disaster=DISASTERS[disaster_key], student=student, disaster_key=disaster_key, String=str)

# Evaluation submit controller
@app.route('/quiz/submit', methods=['POST'])
@login_required
def submit_quiz():
    disaster_type = request.form.get('disaster_type')
    if disaster_type not in DISASTERS:
        flash('Invalid disaster type submission.', 'error')
        return redirect(url_for('dashboard'))

    quiz_data = DISASTERS[disaster_type]['quiz']
    score = 0
    total_questions = len(quiz_data)
    
    # Grade submission answers
    for i, q in enumerate(quiz_data):
        user_ans = request.form.get(f'q_{i}')
        if user_ans == q['answer']:
            score += 1

    # Determine performance rating
    if score >= 9:
        performance = 'Excellent'
    elif score >= 7:
        performance = 'Good'
    elif score >= 5:
        performance = 'Average'
    else:
        performance = 'Needs Improvement'

    student_id = session['student_id']
    
    # Store result in database
    result_id = add_quiz_result(student_id, disaster_type, score, total_questions, performance)
    
    # Calculate XP gains: 50 XP base, plus 20 XP per correct answer
    xp_gain = 50 + (score * 20)
    update_student_xp(student_id, xp_gain)
    
    # Unlock corresponding badge if score is Good or Excellent
    badge_unlocked = False
    if score >= 7:
        badge_map = {
            'earthquake': 'earthquake',
            'flood': 'flood',
            'fire': 'fire',
            'cyclone': 'cyclone',
            'tsunami': 'tsunami'
        }
        badge_name = badge_map.get(disaster_type)
        if badge_name:
            unlocked, current_badges = add_badge(student_id, badge_name)
            if unlocked:
                badge_unlocked = True
                
    # Update Analytics progress database
    update_disaster_progress(student_id, disaster_type, 4)

    return redirect(url_for('quiz_result', result_id=result_id, xp_gain=xp_gain, badge=badge_unlocked))

@app.route('/result/<int:result_id>')
@login_required
def quiz_result(result_id):
    student_id = session['student_id']
    student = get_student_by_id(student_id)
    
    # Fetch result from DB
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM QuizResults WHERE id = ? AND student_id = ?', (result_id, student_id))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        flash('Quiz result not found.', 'error')
        return redirect(url_for('dashboard'))
        
    xp_gain = request.args.get('xp_gain', 0, type=int)
    
    performance_short = row['performance_level'].split()[0] if row['performance_level'] else ''
    return render_template(
        'result.html',
        score=row['score'],
        performance=row['performance_level'],
        performance_short=performance_short,
        disaster_type=row['disaster_type'],
        xp_gain=xp_gain,
        student=student
    )

# AI Chatbot Controller
@app.route('/chatbot')
@login_required
def chatbot():
    student_id = session['student_id']
    student = get_student_by_id(student_id)
    chat_history = get_chat_history(student_id)
    return render_template('chatbot.html', student=student, chat_history=chat_history)

@app.route('/chatbot/send', methods=['POST'])
@login_required
def chatbot_send():
    data = request.json
    user_msg = data.get('message', '').strip().lower()
    student_id = session['student_id']
    
    # Log user message
    add_chat_message(student_id, 'user', data.get('message'))
    
    # AI response keyword matching parsing
    bot_reply = ""
    
    if 'earthquake' in user_msg or 'quake' in user_msg or 'tremor' in user_msg:
        bot_reply = BOT_DATABASE['earthquake']
    elif 'flood' in user_msg or 'evacuate' in user_msg or 'water' in user_msg:
        bot_reply = BOT_DATABASE['flood']
    elif 'fire' in user_msg or 'extinguisher' in user_msg or 'pass' in user_msg or 'smoke' in user_msg:
        bot_reply = BOT_DATABASE['fire']
    elif 'cyclone' in user_msg or 'storm' in user_msg or 'wind' in user_msg or 'hurricane' in user_msg:
        bot_reply = BOT_DATABASE['cyclone']
    elif 'tsunami' in user_msg or 'wave' in user_msg or 'drawback' in user_msg or 'ocean' in user_msg:
        bot_reply = BOT_DATABASE['tsunami']
    elif 'number' in user_msg or 'call' in user_msg or 'phone' in user_msg or 'contact' in user_msg or 'help' in user_msg:
        bot_reply = BOT_DATABASE['contact']
    elif 'preparedness' in user_msg or 'score' in user_msg or 'xp' in user_msg or 'badge' in user_msg:
        bot_reply = BOT_DATABASE['preparedness']
    else:
        bot_reply = "I understand you are asking about safety. Please use keywords like <b>earthquake, flood, fire, cyclone, tsunami, contacts</b>, or <b>preparedness</b> so I can detail official protocol instructions."

    # Log bot reply
    add_chat_message(student_id, 'bot', bot_reply)
    
    return jsonify({'response': bot_reply})

@app.route('/chatbot/clear', methods=['POST'])
@login_required
def chatbot_clear():
    student_id = session['student_id']
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM ChatHistory WHERE student_id = ?', (student_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# Drone Simulator Route
@app.route('/drone')
@login_required
def drone_sim():
    student = get_student_by_id(session['student_id'])
    return render_template('drone.html', student=student)

# Student Analytics Dashboard Route
@app.route('/analytics')
@login_required
def student_analytics():
    student_id = session['student_id']
    student = get_student_by_id(student_id)
    analytics = get_analytics_by_student(student_id)
    quiz_results = get_quiz_results_by_student(student_id)
    
    return render_template(
        'analytics.html',
        student=student,
        analytics=analytics,
        quiz_results_json=json.dumps(quiz_results)
    )

# Certificate rendering generator
@app.route('/certificate/generate')
@login_required
def download_certificate():
    student_id = session['student_id']
    student = get_student_by_id(student_id)
    analytics = get_analytics_by_student(student_id)
    
    if analytics['preparedness_percentage'] < 80:
        flash("Certificate locked. Reach 80% Preparedness first.", "error")
        return redirect(url_for('dashboard'))
        
    date_str = datetime.now().strftime("%B %d, %Y")
    
    return render_template('certificate.html', student=student, date=date_str)

# API Operations
@app.route('/api/update_progress', methods=['POST'])
@login_required
def api_update_progress():
    data = request.json
    student_id = session['student_id']
    disaster = data.get('disaster')
    progress = data.get('progress')
    score = data.get('score', 0)
    
    if disaster and progress:
        update_disaster_progress(student_id, disaster, progress)
        
    if score > 0:
        update_simulation_score(student_id, score)
        update_student_xp(student_id, score)
        
    return jsonify({'success': True})

@app.route('/api/update_video', methods=['POST'])
@login_required
def api_update_video():
    data = request.json
    disaster = data.get('disaster')
    video_url = data.get('video_url')
    
    if not disaster or not video_url:
        return jsonify({'success': False, 'message': 'Missing disaster key or video URL'}), 400
        
    disaster_key = get_disaster_key(disaster)
    if disaster_key not in DISASTERS:
        return jsonify({'success': False, 'message': 'Disaster module not found'}), 404
        
    # Helper to parse and convert youtube url to embed format
    import re
    regex = r'(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([^"&?\/\s]{11})'
    match = re.search(regex, video_url)
    if match:
        embed_url = f"https://www.youtube.com/embed/{match.group(1)}"
    else:
        embed_url = video_url
        
    set_disaster_video(disaster_key, embed_url)
    return jsonify({'success': True, 'embed_url': embed_url})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
