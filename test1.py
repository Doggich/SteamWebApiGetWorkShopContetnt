import os
import argparse
from dotenv import load_dotenv
from steam_web_api import Steam

load_dotenv()


def get_owned_games_by_steam_id(id_: str) -> None:
    KEY = os.environ.get("STEAM_API_KEY")
    steam = Steam(KEY)

    user = steam.users.get_user_details(id_)
    dict_ = steam.users.get_owned_games(id_)

    print("-" * 25)
    print(f"STEAM GAMES COLLECTION")
    print("-" * 25)
    print(f"👤 Player: {user['player']['personaname']}")
    if user['player'].get('realname'):
        print(f"📛 Real Name: {user['player']['realname']}")
    print(f"📊 Total Games: {dict_['game_count']}")
    print("-" * 25)
    print()

    temp_games = dict_['games']
    temp_games.sort(key=lambda x: x.get('playtime_forever', 0), reverse=True)

    # Группируем игры по времени игры
    never_played = [g for g in temp_games if g.get('playtime_forever', 0) == 0]
    played_less_than_hour = [g for g in temp_games if 0 < g.get('playtime_forever', 0) < 60]
    played_more_than_hour = [g for g in temp_games if g.get('playtime_forever', 0) >= 60]

    print("🔥 MOST PLAYED GAMES (10+ hours):")
    print("─" * 40)
    for game in played_more_than_hour:
        hours = game['playtime_forever'] // 60
        if hours >= 10:
            print(f"  ▸ {game['name']:<35} {hours:3d} hours")
    print()

    print("🎯 RECENTLY PLAYED (1-10 hours):")
    print("─" * 40)
    for game in played_more_than_hour:
        hours = game['playtime_forever'] // 60
        if hours < 10:
            print(f"  ▸ {game['name']:<35} {hours:2d} hours")
    print()

    print("⏳ TRIED (< 1 hour):")
    print("─" * 40)
    for game in played_less_than_hour:
        minutes = game['playtime_forever']
        print(f"  ▸ {game['name']:<35} {minutes:2d} min")
    print()

    print("📦 NEVER PLAYED:")
    print("─" * 40)
    for game in never_played[:10]:
        print(f"  ▸ {game['name']}")
    if len(never_played) > 10:
        print(f"  ... and {len(never_played) - 10} more")
    print()

    # Статистика
    total_hours = sum(g['playtime_forever'] for g in temp_games) // 60
    print("📈 STATISTICS:")
    print("─" * 40)
    print(f"  Total playtime: {total_hours} hours")
    print(f"  Never played: {len(never_played)} games ({len(never_played)/len(temp_games)*100:.1f}%)")
    print(f"  Played > 1 hour: {len(played_more_than_hour)} games")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("user_id", type=str, help="User ID from Steam profile")

    args = parser.parse_args()

    get_owned_games_by_steam_id(args.user_id)


if __name__ == "__main__":
    main()
