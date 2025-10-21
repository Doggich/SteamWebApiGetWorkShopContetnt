import os
import requests
from steam_web_api import Steam
from dotenv import load_dotenv
import argparse
import sys
from datetime import datetime

load_dotenv()


class SteamWorkshopSearcher:
    def __init__(self):
        self.KEY = os.environ.get("STEAM_API_KEY")
        if not self.KEY:
            raise ValueError("❌ STEAM_API_KEY not found in environment")

        self.steam = Steam(self.KEY)
        self.session = requests.Session()

    def search_workshop(self, app_id, search_text, num_results=10):
        print(f"🔍 Search in the workshop...")
        print(f"   Game: {app_id}")
        print(f"   Request: '{search_text}'")
        print(f"   Result: {num_results}")

        url = "https://api.steampowered.com/IPublishedFileService/QueryFiles/v1/"

        params = {
            'key': self.KEY,
            'appid': app_id,
            'search_text': search_text,
            'numperpage': num_results,
            'return_metadata': True,
            'return_tags': True,
            'return_vote_data': True,
            'return_children': True,
            'return_short_description': True,
            'return_details': True,
            'query_type': 1,
            'cursor': '*'
        }

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if 'response' not in data:
                print("❌ The API response is missing 'response'")
                return None

            if 'publishedfiledetails' not in data['response']:
                print("❌ Not included in the answer 'publishedfiledetails'")
                return None

            items = data['response']['publishedfiledetails']

            if not items:
                print("ℹ️ Nothing was found for your request.")
                return data

            print(f"✅ Items found: {len(items)}")

            creator_ids = [str(item.get('creator', '')) for item in items if item.get('creator')]

            if creator_ids:
                print(f"👤 Obtaining information about the authors...")
                users_info = self.get_users_info(creator_ids)
                for item in items:
                    creator_id = str(item.get('creator', ''))
                    if creator_id in users_info:
                        item['creator_info'] = users_info[creator_id]

            return data

        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return None
        except Exception as e:
            print(f"❌ Error while searching: {e}")
            return None

    def get_users_info(self, steamids):
        url = "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/"

        steamids_str = ','.join(steamids)
        params = {
            'key': self.KEY,
            'steamids': steamids_str
        }

        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            users_info = {}
            if 'response' in data and 'players' in data['response']:
                for player in data['response']['players']:
                    steamid = player['steamid']
                    users_info[steamid] = {
                        'personaname': player.get('personaname', 'Unknown'),
                        'profileurl': player.get('profileurl', ''),
                        'avatar': player.get('avatar', ''),
                        'avatarmedium': player.get('avatarmedium', ''),
                        'avatarfull': player.get('avatarfull', '')
                    }
            return users_info

        except Exception as e:
            print(f"⚠️ Не удалось получить информацию о пользователях: {e}")
            return {}

    def print_results(self, results):
        if not results:
            print("❌ No data to display")
            return

        if 'response' not in results:
            print("❌ Invalid response format")
            return

        items = results['response'].get('publishedfiledetails', [])

        if not items:
            print("🎯 Nothing found matching your request.")
            print("💡 Try:")
            print("   - Change search query")
            print("   - Check the game's App ID")
            print("   - Use more general keywords")
            return

        print(f"\n🎉 RESULTS FOUND: {len(items)}")
        print("=" * 80)

        for i, item in enumerate(items, 1):
            print(f"\n📁 RESULT #{i}")
            print("-" * 50)
            print(f"📛 Name: {item.get('title', 'N/A')}")
            print(f"🆔 ID: {item.get('publishedfileid', 'N/A')}")

            creator_info = item.get('creator_info', {})
            if creator_info:
                print(f"👤 Author: {creator_info.get('personaname', 'Unknown')}")
                print(f"🔗 Profile: {creator_info.get('profileurl', '')}")
            else:
                creator_id = item.get('creator', 'N/A')
                if creator_id != 'N/A':
                    print(f"👤 Author ID: {creator_id}")

            print(f"📊 Views: {item.get('views', 0):,}")
            print(f"⭐ Subscriptions: {item.get('subscriptions', 0):,}")
            print(f"❤️ Favorites: {item.get('favorited', 0):,}")

            vote_data = item.get('vote_data', {})
            if vote_data:
                print(f"🔼 Vote: {vote_data.get('score', 0)}")

            time_created = item.get('time_created', None)
            if time_created:
                created_date = datetime.fromtimestamp(time_created)
                print(f"📅 Created: {created_date.strftime('%Y-%m-%d %H:%M')}")

            description = item.get('file_description', '')
            if description:
                if len(description) > 200:
                    description = description[:200] + "..."
                print(f"📝 Description: {description}")

            tags = item.get('tags', [])
            if tags:
                tag_names = [tag.get('tag', '') for tag in tags if tag.get('tag')]
                if tag_names:
                    print(f"🏷️ Tags: {', '.join(tag_names)}")

            file_id = item.get('publishedfileid', '')
            if file_id:
                print(f"🔗 Link: https://steamcommunity.com/sharedfiles/filedetails/?id={file_id}")

            print("-" * 50)

    def get_popular_games(self):
        return {
            730: "Counter-Strike: Global Offensive",
            440: "Team Fortress 2",
            4000: "Garry's Mod",
            550: "Left 4 Dead 2",
            620: "Portal 2",
            431960: "Wallpaper Engine",
            108600: "Project Zomboid",
            394360: "Hearts of Iron IV",
            236850: "Euro Truck Simulator 2",
            244850: "Space Engineers"
        }


def main():
    parser = argparse.ArgumentParser(
        description="🔍 Search in the workshop Steam",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples of use:
  \033[38;2;250;218;122mpython\033[0m \033[1msteam_workshop_search.py\033[0m 730 \033[38;2;11;166;223m"map"\033[0m \033[38;2;122;122;115m-n 5\033[0m
  \033[38;2;250;218;122mpython\033[0m \033[1msteam_workshop_search.py\033[0m 440 \033[38;2;11;166;223m"hat"\033[0m
  \033[38;2;250;218;122mpython\033[0m \033[1msteam_workshop_search.py\033[0m 431960 \033[38;2;11;166;223m"anime"\033[0m

Popular App ID:
  ┌───────────────────────────────┐
  │ \033[1m\033[3m730\033[0m      \033[38;2;105;218;154mCounter-Strike 2\033[0m     │
  │───────────────────────────────│
  │ \033[1m\033[3m440\033[0m      \033[38;2;105;218;154mTeam Fortress 2\033[0m      │
  │───────────────────────────────│
  │ \033[1m\033[3m4000\033[0m     \033[38;2;105;218;154mGarry's Mod\033[0m          │
  │───────────────────────────────│
  │ \033[1m\033[3m431960\033[0m   \033[38;2;105;218;154mWallpaper Engine\033[0m     │
  └───────────────────────────────┘
        """
    )

    parser.add_argument("app_id", type=int, nargs="?", help="Game App ID")
    parser.add_argument("search_query", type=str, nargs="?", help="Search query")
    parser.add_argument("-n", "--num_results", type=int, default=10,
                        help="Number of results (default: 10)")
    parser.add_argument("--list-games", action="store_true",
                        help="Show list of popular games")

    args = parser.parse_args()

    if args.list_games:
        searcher = SteamWorkshopSearcher()
        games = searcher.get_popular_games()
        print("🎮 Popular games from the workshop:")
        for app_id, name in games.items():
            print(f"  {app_id}: {name}")
        return

    try:
        searcher = SteamWorkshopSearcher()

        results = searcher.search_workshop(
            args.app_id,
            args.search_query,
            args.num_results
        )

        searcher.print_results(results)

    except ValueError as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure you have it set in your .env file. STEAM_API_KEY")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Completed by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
    