from flask import Flask, render_template_string
from google.transit import gtfs_realtime_pb2
import requests
from datetime import datetime

app = Flask(__name__)
FEED_URL = 'https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2Fgtfs'

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <meta http-equiv="refresh" content="30">
    <style>
        body { 
            background: #000;
            color: #fff;
            font-family: 'Helvetica Neue', Arial, sans-serif;
            margin: 0;
            padding: 15px;
            overflow: hidden;
        }
        .header {
            background: #EE352E;
            color: white;
            padding: 25px 35px;
            font-size: 70px;
            font-weight: bold;
            margin-bottom: 15px;
            border-radius: 6px;
            text-align: center;
        }
        .train-list {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .train {
            background: #1a1a1a;
            padding: 40px 50px;
            border-left: 5px solid #EE352E;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-radius: 4px;
        }
        .route {
            background: #EE352E;
            color: white;
            width: 120px;
            height: 120px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 85px;
        }
        .time {
            font-size: 120px;
            font-weight: bold;
        }
        .min-label {
            font-size: 50px;
            color: #999;
            margin-left: 8px;
        }
    </style>
</head>
<body>
    <div class="header">66th St-Lincoln Center → Downtown</div>
    <div class="train-list">
    {% for train in trains %}
        <div class="train">
            <div class="route">{{ train.route }}</div>
            <div>
                <span class="time">{{ train.minutes }}</span>
                <span class="min-label">min</span>
            </div>
        </div>
    {% endfor %}
    </div>
</body>
</html>
'''

def get_train_times(stop_id='124S'):
    feed = gtfs_realtime_pb2.FeedMessage()
    response = requests.get(FEED_URL)
    feed.ParseFromString(response.content)
    
    arrivals = []
    current_time = datetime.now().timestamp()
    
    for entity in feed.entity:
        if entity.HasField('trip_update'):
            for stop in entity.trip_update.stop_time_update:
                if stop.stop_id == stop_id:
                    arrival_time = stop.arrival.time
                    minutes_away = int((arrival_time - current_time) / 60)
                    
                    if minutes_away >= 0:
                        arrivals.append({
                            'route': entity.trip_update.trip.route_id,
                            'minutes': minutes_away,
                            'time': datetime.fromtimestamp(arrival_time).strftime('%I:%M %p')
                        })
    
    arrivals.sort(key=lambda x: x['minutes'])
    return arrivals[:3]

@app.route('/')
def index():
    return render_template_string(HTML, trains=get_train_times())

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)