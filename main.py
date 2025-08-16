#!/usr/bin/env python3
"""
Eden's Garden - Terminal Farming Game
A farming simulation game inspired by Stardew Valley
"""

import os
import sys
import time
from datetime import datetime, timedelta
from farm_game import Farm, ConfigManager


class GameUI:
    """Terminal UI for the farming game"""
    
    def __init__(self):
        self.config = ConfigManager('game_config.csv')
        self.farm = None
        self.running = True
        self.auto_save_interval = 60  # Auto-save every 60 seconds
        self.last_save_time = datetime.now()
    
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def format_time(self, td: timedelta) -> str:
        """Format timedelta to readable string"""
        if td is None:
            return "N/A"
        
        total_seconds = int(td.total_seconds())
        if total_seconds <= 0:
            return "Ready!"
        
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    def display_header(self):
        """Display game header"""
        print("=" * 80)
        print(" " * 25 + "🌻 EDEN'S GARDEN 🌻")
        print("=" * 80)
        
        # Check win condition
        if self.farm.gold >= self.config.get('winning_gold'):
            print("\n" + "★" * 80)
            print(" " * 20 + "🎉 CONGRATULATIONS! YOU WON! 🎉")
            print(f" " * 15 + f"You reached {self.farm.gold:,} gold coins!")
            print("★" * 80 + "\n")
    
    def display_resources(self):
        """Display player resources"""
        print("\n📊 FARM STATUS")
        print("-" * 40)
        print(f"💰 Gold: {self.farm.gold:,} coins")
        print(f"⚙️  Equipment Level: {self.farm.equipment_level}")
        print(f"👷 Workers: {len(self.farm.get_idle_workers())} idle / {len(self.farm.workers)} total")
        print(f"🌱 Plots: {len(self.farm.get_empty_plots())} empty / {len(self.farm.plots)} total")
        
        print("\n📦 INVENTORY")
        print("-" * 40)
        print(f"🍅 Tomato Seeds: {self.farm.seeds['tomato']}")
        print(f"🍇 Blueberry Seeds: {self.farm.seeds['blueberry']}")
        print(f"🍓 Strawberry Seeds: {self.farm.seeds['strawberry']}")
        print(f"🐄 Available Cows: {self.farm.cows_available}")
        
        print("\n🏪 HARVESTED GOODS")
        print("-" * 40)
        print(f"🍅 Tomatoes: {self.farm.harvested['tomato']}")
        print(f"🍇 Blueberries: {self.farm.harvested['blueberry']}")
        print(f"🍓 Strawberries: {self.farm.harvested['strawberry']}")
        print(f"🥛 Milk (gallons): {self.farm.harvested['milk']}")
    
    def display_plots(self):
        """Display plot information"""
        print("\n🌾 FARM PLOTS")
        print("-" * 40)
        
        current_time = datetime.now()
        
        for plot in self.farm.plots:
            status = ""
            icon = "🌱"
            
            if plot.is_dead:
                status = "💀 Dead - Clear to replant"
                icon = "💀"
            elif plot.crop_type is None:
                status = "Empty"
                icon = "⬜"
            else:
                # Get appropriate icon
                if plot.crop_type == 'tomato':
                    icon = "🍅"
                elif plot.crop_type == 'blueberry':
                    icon = "🍇"
                elif plot.crop_type == 'strawberry':
                    icon = "🍓"
                elif plot.crop_type == 'cow':
                    icon = "🐄"
                
                # Get status
                if plot.ready_to_harvest > 0:
                    status = f"{plot.crop_type.capitalize()} - {plot.ready_to_harvest} ready to harvest!"
                else:
                    time_to_harvest = plot.get_time_to_next_harvest(current_time, self.config)
                    status = f"{plot.crop_type.capitalize()} - Next in {self.format_time(time_to_harvest)}"
                
                # Add yield info
                productivity_boost = 1 + (self.farm.equipment_level - 1) * self.config.get('equipment_productivity_boost')
                if plot.crop_type == 'tomato':
                    max_yield = int(self.config.get('tomato_lifetime_yield') * productivity_boost)
                elif plot.crop_type == 'blueberry':
                    max_yield = int(self.config.get('blueberry_lifetime_yield') * productivity_boost)
                elif plot.crop_type == 'strawberry':
                    max_yield = int(self.config.get('strawberry_lifetime_yield') * productivity_boost)
                elif plot.crop_type == 'cow':
                    max_yield = int(self.config.get('cow_lifetime_yield') * productivity_boost)
                
                status += f" [{plot.total_harvested}/{max_yield}]"
                
                # Warning if near death
                if plot.death_time and not plot.is_dead:
                    time_to_death = plot.death_time - current_time
                    if time_to_death.total_seconds() < 600:  # Less than 10 minutes
                        status += " ⚠️ SPOILING SOON!"
            
            print(f"{icon} Plot {plot.plot_id + 1}: {status}")
    
    def display_workers(self):
        """Display worker status"""
        print("\n👷 WORKERS")
        print("-" * 40)
        
        current_time = datetime.now()
        
        for worker in self.farm.workers:
            if worker.is_busy:
                time_remaining = worker.get_time_remaining(current_time, self.config)
                task_desc = f"{worker.task_type} - {self.format_time(time_remaining)} remaining"
                print(f"Worker {worker.worker_id + 1}: 🔨 Busy ({task_desc})")
            else:
                print(f"Worker {worker.worker_id + 1}: ✅ Idle")
    
    def display_menu(self):
        """Display action menu"""
        print("\n📋 ACTIONS")
        print("-" * 40)
        print("FARMING:")
        print("  [1] Plant Tomatoes       [2] Plant Blueberries")
        print("  [3] Plant Strawberries   [4] Place Cow")
        print("  [5] Harvest Plot         [6] Harvest All")
        print("  [21] Clear Dead Plot")
        
        print("\nSELLING:")
        print("  [7] Sell Tomatoes        [8] Sell Blueberries")
        print("  [9] Sell Strawberries    [10] Sell Milk")
        print("  [11] Sell All")
        
        print("\nSHOP:")
        print("  [12] Buy Tomato Seeds    [13] Buy Blueberry Seeds")
        print("  [14] Buy Strawberries    [15] Buy Cow")
        print("  [16] Buy Land Plot")
        
        print("\nUPGRADES:")
        print("  [17] Hire Worker         [18] Upgrade Equipment")
        
        print("\nGAME:")
        print("  [19] Save Game           [20] Help")
        print("  [0] Exit Game")
    
    def display_help(self):
        """Display help information"""
        self.clear_screen()
        print("=" * 80)
        print(" " * 35 + "HELP")
        print("=" * 80)
        
        print("\n🎯 GOAL:")
        print(f"  Earn {self.config.get('winning_gold'):,} gold coins to win!")
        
        print("\n🌱 CROPS:")
        print(f"  🍅 Tomatoes: Grow every {self.config.get('tomato_grow_time_minutes')} min, " +
              f"yield {self.config.get('tomato_lifetime_yield')}, sell for {self.config.get('tomato_sell_price')} gold")
        print(f"  🍇 Blueberries: Grow every {self.config.get('blueberry_grow_time_minutes')} min, " +
              f"yield {self.config.get('blueberry_lifetime_yield')}, sell for {self.config.get('blueberry_sell_price')} gold")
        print(f"  🍓 Strawberries: Grow every {self.config.get('strawberry_grow_time_minutes')} min, " +
              f"yield {self.config.get('strawberry_lifetime_yield')}, sell for {self.config.get('strawberry_sell_price')} gold")
        
        print("\n🐄 ANIMALS:")
        print(f"  Cows: Produce milk every {self.config.get('cow_milk_time_minutes')} min, " +
              f"yield {self.config.get('cow_lifetime_yield')} gallons, sell for {self.config.get('milk_sell_price')} gold/gallon")
        
        print("\n👷 WORKERS:")
        print(f"  Workers automatically plant and harvest")
        print(f"  Each action takes {self.config.get('worker_action_time_minutes')} minutes")
        print(f"  Cost: {self.config.get('worker_cost')} gold each")
        
        print("\n⚙️ EQUIPMENT:")
        print(f"  Each upgrade increases productivity by {int(self.config.get('equipment_productivity_boost') * 100)}%")
        print(f"  Cost: {self.config.get('equipment_upgrade_cost')} gold per level")
        
        print("\n⚠️ IMPORTANT:")
        print(f"  Crops/animals die {self.config.get('spoil_time_minutes')} minutes after final yield")
        print("  Harvest before they spoil or lose everything!")
        print("  The game continues running even when closed (auto-saves)")
        
        input("\nPress Enter to continue...")
    
    def get_plot_choice(self, action: str) -> int:
        """Get plot selection from user"""
        print(f"\nSelect plot for {action} (1-{len(self.farm.plots)}, 0 to cancel): ", end="")
        try:
            choice = int(input())
            if choice == 0:
                return -1
            if 1 <= choice <= len(self.farm.plots):
                return choice - 1
        except ValueError:
            pass
        return -1
    
    def get_amount(self, item: str, max_amount: int = None) -> int:
        """Get amount from user"""
        if max_amount:
            print(f"\nHow many {item}? (max: {max_amount}, 0 to cancel): ", end="")
        else:
            print(f"\nHow many {item}? (0 to cancel): ", end="")
        
        try:
            amount = int(input())
            if amount < 0:
                return 0
            if max_amount and amount > max_amount:
                return max_amount
            return amount
        except ValueError:
            return 0
    
    def process_action(self, choice: str):
        """Process user action"""
        self.farm.update()  # Update farm state before action
        
        try:
            choice_num = int(choice)
        except ValueError:
            print("\n❌ Invalid choice!")
            time.sleep(1)
            return
        
        # Plant actions
        if choice_num == 1:  # Plant Tomatoes
            plot_id = self.get_plot_choice("planting tomatoes")
            if plot_id >= 0:
                if self.farm.plant_crop('tomato', plot_id):
                    print("\n✅ Tomatoes planted!")
                else:
                    print("\n❌ Cannot plant there!")
                time.sleep(1)
        
        elif choice_num == 2:  # Plant Blueberries
            plot_id = self.get_plot_choice("planting blueberries")
            if plot_id >= 0:
                if self.farm.plant_crop('blueberry', plot_id):
                    print("\n✅ Blueberries planted!")
                else:
                    print("\n❌ Cannot plant there!")
                time.sleep(1)
        
        elif choice_num == 3:  # Plant Strawberries
            plot_id = self.get_plot_choice("planting strawberries")
            if plot_id >= 0:
                if self.farm.plant_crop('strawberry', plot_id):
                    print("\n✅ Strawberries planted!")
                else:
                    print("\n❌ Cannot plant there!")
                time.sleep(1)
        
        elif choice_num == 4:  # Place Cow
            plot_id = self.get_plot_choice("placing cow")
            if plot_id >= 0:
                if self.farm.plant_crop('cow', plot_id):
                    print("\n✅ Cow placed!")
                else:
                    print("\n❌ Cannot place there!")
                time.sleep(1)
        
        elif choice_num == 5:  # Harvest Plot
            plot_id = self.get_plot_choice("harvesting")
            if plot_id >= 0:
                amount = self.farm.harvest_plot(plot_id)
                if amount > 0:
                    print(f"\n✅ Harvested {amount} items!")
                else:
                    print("\n❌ Nothing to harvest!")
                time.sleep(1)
        
        elif choice_num == 6:  # Harvest All
            total = 0
            for i in range(len(self.farm.plots)):
                total += self.farm.harvest_plot(i)
            if total > 0:
                print(f"\n✅ Harvested {total} items total!")
            else:
                print("\n❌ Nothing to harvest!")
            time.sleep(1)
        
        # Sell actions
        elif choice_num == 7:  # Sell Tomatoes
            amount = self.get_amount("tomatoes to sell", self.farm.harvested['tomato'])
            if amount > 0:
                earned = self.farm.sell_produce('tomato', amount)
                if earned > 0:
                    print(f"\n✅ Sold {amount} tomatoes for {earned} gold!")
                else:
                    print("\n❌ Cannot sell!")
                time.sleep(1)
        
        elif choice_num == 8:  # Sell Blueberries
            amount = self.get_amount("blueberries to sell", self.farm.harvested['blueberry'])
            if amount > 0:
                earned = self.farm.sell_produce('blueberry', amount)
                if earned > 0:
                    print(f"\n✅ Sold {amount} blueberries for {earned} gold!")
                else:
                    print("\n❌ Cannot sell!")
                time.sleep(1)
        
        elif choice_num == 9:  # Sell Strawberries
            amount = self.get_amount("strawberries to sell", self.farm.harvested['strawberry'])
            if amount > 0:
                earned = self.farm.sell_produce('strawberry', amount)
                if earned > 0:
                    print(f"\n✅ Sold {amount} strawberries for {earned} gold!")
                else:
                    print("\n❌ Cannot sell!")
                time.sleep(1)
        
        elif choice_num == 10:  # Sell Milk
            amount = self.get_amount("gallons of milk to sell", self.farm.harvested['milk'])
            if amount > 0:
                earned = self.farm.sell_produce('milk', amount)
                if earned > 0:
                    print(f"\n✅ Sold {amount} gallons of milk for {earned} gold!")
                else:
                    print("\n❌ Cannot sell!")
                time.sleep(1)
        
        elif choice_num == 11:  # Sell All
            total_earned = 0
            for produce_type in ['tomato', 'blueberry', 'strawberry', 'milk']:
                if self.farm.harvested[produce_type] > 0:
                    earned = self.farm.sell_produce(produce_type, self.farm.harvested[produce_type])
                    total_earned += earned
            
            if total_earned > 0:
                print(f"\n✅ Sold all produce for {total_earned} gold!")
            else:
                print("\n❌ Nothing to sell!")
            time.sleep(1)
        
        # Shop actions
        elif choice_num == 12:  # Buy Tomato Seeds
            print(f"Cost: {self.config.get('tomato_seed_cost')} gold each")
            amount = self.get_amount("tomato seeds to buy")
            if amount > 0:
                if self.farm.buy_seeds('tomato', amount):
                    print(f"\n✅ Bought {amount} tomato seeds!")
                else:
                    print("\n❌ Not enough gold!")
                time.sleep(1)
        
        elif choice_num == 13:  # Buy Blueberry Seeds
            print(f"Cost: {self.config.get('blueberry_seed_cost')} gold each")
            amount = self.get_amount("blueberry seeds to buy")
            if amount > 0:
                if self.farm.buy_seeds('blueberry', amount):
                    print(f"\n✅ Bought {amount} blueberry seeds!")
                else:
                    print("\n❌ Not enough gold!")
                time.sleep(1)
        
        elif choice_num == 14:  # Buy Strawberries
            bundle_size = int(self.config.get('strawberry_bundle_size'))
            bundle_cost = self.config.get('strawberry_bundle_cost')
            print(f"Cost: {bundle_cost} gold per bundle ({bundle_size} seeds)")
            amount = self.get_amount("strawberry bundles to buy")
            if amount > 0:
                if self.farm.buy_seeds('strawberry', amount):
                    print(f"\n✅ Bought {amount} bundles ({amount * bundle_size} seeds)!")
                else:
                    print("\n❌ Not enough gold!")
                time.sleep(1)
        
        elif choice_num == 15:  # Buy Cow
            print(f"Cost: {self.config.get('cow_cost')} gold each")
            amount = self.get_amount("cows to buy")
            if amount > 0:
                if self.farm.buy_cow(amount):
                    print(f"\n✅ Bought {amount} cows!")
                else:
                    print("\n❌ Not enough gold!")
                time.sleep(1)
        
        elif choice_num == 16:  # Buy Land Plot
            print(f"Cost: {self.config.get('plot_cost')} gold")
            if self.farm.buy_plot():
                print(f"\n✅ Bought new plot! Now have {len(self.farm.plots)} plots.")
            else:
                print("\n❌ Not enough gold!")
            time.sleep(1)
        
        # Upgrade actions
        elif choice_num == 17:  # Hire Worker
            print(f"Cost: {self.config.get('worker_cost')} gold")
            if self.farm.hire_worker():
                print(f"\n✅ Hired new worker! Now have {len(self.farm.workers)} workers.")
            else:
                print("\n❌ Not enough gold!")
            time.sleep(1)
        
        elif choice_num == 18:  # Upgrade Equipment
            print(f"Cost: {self.config.get('equipment_upgrade_cost')} gold")
            if self.farm.upgrade_equipment():
                print(f"\n✅ Upgraded equipment to level {self.farm.equipment_level}!")
                boost = int((self.farm.equipment_level - 1) * self.config.get('equipment_productivity_boost') * 100)
                print(f"   Productivity boost: +{boost}%")
            else:
                print("\n❌ Not enough gold!")
            time.sleep(1)
        
        # Game actions
        elif choice_num == 19:  # Save Game
            self.farm.save_game('savegame.json')
            print("\n✅ Game saved!")
            time.sleep(1)
        
        elif choice_num == 20:  # Help
            self.display_help()
        
        elif choice_num == 21:  # Clear Dead Plot
            plot_id = self.get_plot_choice("clearing dead plot")
            if plot_id >= 0:
                if self.farm.clear_dead_plot(plot_id):
                    print("\n✅ Dead plot cleared! You can now replant.")
                else:
                    print("\n❌ Cannot clear this plot! (Plot must be dead)")
                time.sleep(1)
        
        elif choice_num == 0:  # Exit
            self.running = False
    
    def run(self):
        """Main game loop"""
        # Try to load saved game
        self.farm = Farm.load_game(self.config, 'savegame.json')
        
        if self.farm:
            print("\n✅ Loaded saved game!")
            print(f"   Welcome back! Your farm has been running while you were away.")
            time.sleep(2)
        else:
            print("\n🌱 Starting new game...")
            self.farm = Farm(self.config)
            time.sleep(2)
        
        while self.running:
            # Update farm state
            self.farm.update()
            
            # Auto-save periodically
            if (datetime.now() - self.last_save_time).total_seconds() > self.auto_save_interval:
                self.farm.save_game('savegame.json')
                self.last_save_time = datetime.now()
            
            # Display UI
            self.clear_screen()
            self.display_header()
            self.display_resources()
            self.display_plots()
            self.display_workers()
            self.display_menu()
            
            # Get user input
            print("\nChoice: ", end="")
            choice = input().strip()
            
            if choice:
                self.process_action(choice)
        
        # Save before exit
        print("\n💾 Saving game...")
        self.farm.save_game('savegame.json')
        print("✅ Game saved! Your farm will continue running while you're away.")
        print("👋 Thanks for playing Eden's Garden!")


def main():
    """Main entry point"""
    game = GameUI()
    
    try:
        game.run()
    except KeyboardInterrupt:
        print("\n\n⚠️ Game interrupted! Saving...")
        if game.farm:
            game.farm.save_game('savegame.json')
            print("✅ Game saved!")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("Attempting to save game...")
        if game.farm:
            game.farm.save_game('savegame.json')
            print("✅ Emergency save completed!")


if __name__ == "__main__":
    main()
