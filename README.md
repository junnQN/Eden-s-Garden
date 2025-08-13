# 🌻 Eden's Garden - Terminal Farming Game

A terminal-based farming simulation game inspired by Stardew Valley. Grow crops, raise cows, and build your farm empire to reach 1 million gold coins!

## 🎮 Features

- **Persistent Gameplay**: Your farm continues to operate even when the game is closed
- **Multiple Crop Types**: Grow tomatoes, blueberries, and strawberries
- **Animal Husbandry**: Raise dairy cows for milk production
- **Worker Management**: Hire workers to automate farming tasks
- **Equipment Upgrades**: Increase productivity with better equipment
- **Expandable Farm**: Buy more land plots to grow your operation
- **Customizable Parameters**: All game values can be adjusted via CSV configuration

## 🚀 Quick Start Guide

### Prerequisites
- **Python 3.6 or higher** (Check with `python --version`)
- **Terminal/Command Prompt** with Unicode support (for emojis)
- No external libraries needed - uses only Python standard library!

### Installation Steps

#### Option 1: Clone with Git
```bash
git clone https://github.com/junnQN/Eden-s-Garden.git
cd Eden-s-Garden
```

#### Option 2: Download ZIP
1. Download the repository as a ZIP file
2. Extract to your desired location
3. Open terminal/command prompt in the extracted folder

### Starting the Game

**Windows:**
```bash
python main.py
```

**macOS/Linux:**
```bash
python3 main.py
```

### First Time Players
When you start the game for the first time:
1. The game will create a new save file automatically
2. You'll start with basic resources (see Starting Resources below)
3. Type the number of your desired action and press Enter
4. Type `20` for help at any time

## 🎯 Game Objective

Your goal is to earn **1,000,000 gold coins** by managing your farm efficiently!

## 🌱 Gameplay Mechanics

### Starting Resources
- 100 gold coins
- 3 plots of land
- 10 tomato seeds
- 10 blueberry seeds
- 2 dairy cows
- 1 worker
- Level 1 equipment

### Crops & Animals

| Type | Growth Time | Total Yield | Sell Price |
|------|------------|-------------|------------|
| 🍅 Tomatoes | 10 minutes | 40 items | 5 gold each |
| 🫐 Blueberries | 15 minutes | 40 items | 8 gold each |
| 🍓 Strawberries | 5 minutes | 20 items | 3 gold each |
| 🐄 Cows (Milk) | 30 minutes | 100 gallons | 15 gold/gallon |

### Shop Prices

| Item | Cost |
|------|------|
| Tomato Seeds | 30 gold each |
| Blueberry Seeds | 50 gold each |
| Strawberry Bundle (10 seeds) | 400 gold |
| Dairy Cow | 100 gold each |
| Land Plot | 500 gold each |
| Worker | 500 gold each |
| Equipment Upgrade | 500 gold per level |

### Important Notes

- **Spoilage System**: Crops and animals die 60 minutes after reaching maximum yield. Harvest before they spoil!
- **Workers**: Automatically plant seeds and harvest crops. Each action takes 2 minutes.
- **Equipment**: Each upgrade level increases productivity by 10%.
- **Persistence**: The game saves automatically every 60 seconds and when you exit.

## 🎮 How to Play

### Game Controls
The game uses a simple numbered menu system:
1. Read the available options on screen
2. Type the number of your choice
3. Press Enter to confirm
4. Follow any additional prompts

### Menu Options Guide

| Action | Menu Numbers | Description |
|--------|-------------|-------------|
| **🌱 Plant** | 1-4 | Plant crops or place cows on available plots |
| **🌾 Harvest** | 5-6 | Collect ready crops and milk |
| **💰 Sell** | 7-11 | Sell your harvested goods for gold |
| **🛒 Shop** | 12-16 | Buy seeds, animals, and land |
| **⬆️ Upgrade** | 17-18 | Improve equipment and hire workers |
| **💾 Save** | 19 | Manually save your progress |
| **❓ Help** | 20 | View in-game help and tips |
| **🚪 Exit** | 0 | Save and quit the game |

### Step-by-Step Beginner's Guide

1. **Start Small**: Plant your free tomato seeds first (Option 1)
2. **Wait for Growth**: Check the growth timer displayed
3. **Harvest on Time**: Use option 5 when crops are ready (before 60 min spoilage!)
4. **Sell Produce**: Use options 7-11 to convert crops to gold
5. **Reinvest**: Buy more seeds or your first worker
6. **Expand**: Purchase additional land plots when you can afford them
7. **Automate**: Hire workers to plant and harvest automatically

## ⚙️ Configuration

You can customize game parameters by editing `game_config.csv`. This allows you to:
- Adjust crop growth times
- Change prices and costs
- Modify yields and productivity
- Balance the game difficulty

## 📁 File Structure

```
Eden-s-Garden/
├── main.py           # Main game interface and UI
├── farm_game.py      # Core game engine and logic
├── game_config.csv   # Configurable game parameters
├── savegame.json     # Save file (created automatically)
└── README.md         # This file
```

## 💾 Save System

- The game auto-saves every 60 seconds
- Manual save available through the menu (option 19)
- Save file: `savegame.json`
- Your farm continues to operate based on real time even when the game is closed

## 🐛 Troubleshooting

### Common Issues & Solutions

| Problem | Solution |
|---------|----------|
| **Game won't start** | • Check Python version: `python --version` (need 3.6+)<br>• Ensure you're in the game directory<br>• Verify `main.py` and `farm_game.py` exist |
| **"Module not found" error** | • Make sure all files are in same folder<br>• Try `python3` instead of `python` |
| **Save file corrupted** | • Delete `savegame.json` to reset<br>• Game auto-creates new save |
| **Emojis not showing** | • Terminal doesn't support Unicode<br>• Game still fully playable<br>• Try Windows Terminal or iTerm2 |
| **Numbers not working** | • Ensure NumLock is on<br>• Type number and press Enter |
| **Game seems frozen** | • Game updates on actions<br>• Try pressing Enter<br>• Check if waiting for input |

### Getting Help
- Type `20` in-game for help menu
- Check `game_config.csv` for all game values
- Report issues on GitHub repository

## 📝 Strategy Guide & Tips

### For Beginners
- **First Goal**: Reach 1,000 gold to buy your first worker
- **Best Starter Crop**: Strawberries (fast 5-minute growth)
- **Don't Forget**: Harvest before 60 minutes or crops spoil!
- **Auto-save**: Game saves every 60 seconds automatically

### Advanced Strategies

#### 📈 Profit Optimization
| Strategy | Details | Why It Works |
|----------|---------|-------------|
| **Rush Workers** | Buy workers ASAP | They work 24/7, even when game is closed |
| **Strawberry Start** | Focus on strawberries early | Quick 5-min cycles = fast early gold |
| **Cow Investment** | Get cows after 3-4 workers | High value milk (1500 gold per harvest) |
| **Equipment Scaling** | Upgrade after 5+ workers | 10% boost affects all production |

#### ⏰ Time Management
- Set phone timers for valuable crops
- Check game every 30-45 minutes to avoid spoilage
- Use workers to handle overnight farming
- Plan long-growth crops (cows) before breaks

#### 💰 Economic Tips
1. **Early Game** (0-5,000 gold): Focus on strawberries and workers
2. **Mid Game** (5,000-50,000 gold): Add cows and land plots
3. **Late Game** (50,000+ gold): Max equipment and worker army
4. **Endgame** (500,000+ gold): Optimize all systems for final push

### Common Mistakes to Avoid
- ❌ Forgetting to harvest (60-minute spoilage timer!)
- ❌ Buying land before workers (workers are more valuable early)
- ❌ Ignoring equipment upgrades (they multiply ALL productivity)
- ❌ Not diversifying crops (mix fast and profitable)

## 📜 License

This project is licensed under the Apache-2.0 License.

## 🎉 Enjoy the Game!

Happy farming! May your crops be bountiful and your cows productive! 🌾🐄

---

*Eden's Garden - Where terminal meets farming simulation!*
