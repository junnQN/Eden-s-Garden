import json
import time
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import csv


class ConfigManager:
    """Manages game configuration from CSV file"""
    
    def __init__(self, config_file='game_config.csv'):
        self.config = {}
        self.load_config(config_file)
    
    def load_config(self, config_file):
        """Load configuration from CSV file"""
        try:
            with open(config_file, 'r') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) == 2 and not row[0].startswith('#'):
                        key, value = row
                        try:
                            # Try to convert to integer or float
                            if '.' in value:
                                self.config[key] = float(value)
                            else:
                                self.config[key] = int(value)
                        except ValueError:
                            self.config[key] = value
        except FileNotFoundError:
            print(f"Config file {config_file} not found. Using default values.")
            self._set_defaults()
    
    def _set_defaults(self):
        """Set default configuration values"""
        self.config = {
            'starting_gold': 100,
            'starting_plots': 3,
            'starting_tomato_seeds': 10,
            'starting_blueberry_seeds': 10,
            'starting_strawberry_seeds': 0,
            'starting_cows': 2,
            'starting_workers': 1,
            'starting_equipment_level': 1,
            'tomato_grow_time_minutes': 10,
            'tomato_lifetime_yield': 40,
            'tomato_sell_price': 5,
            'tomato_seed_cost': 30,
            'blueberry_grow_time_minutes': 15,
            'blueberry_lifetime_yield': 40,
            'blueberry_sell_price': 8,
            'blueberry_seed_cost': 50,
            'strawberry_grow_time_minutes': 5,
            'strawberry_lifetime_yield': 20,
            'strawberry_sell_price': 3,
            'strawberry_bundle_cost': 400,
            'strawberry_bundle_size': 10,
            'cow_milk_time_minutes': 30,
            'cow_lifetime_yield': 100,
            'milk_sell_price': 15,
            'cow_cost': 100,
            'worker_cost': 500,
            'worker_action_time_minutes': 2,
            'equipment_upgrade_cost': 500,
            'equipment_productivity_boost': 0.1,
            'plot_cost': 500,
            'spoil_time_minutes': 60,
            'winning_gold': 1000000
        }
    
    def get(self, key, default=None):
        return self.config.get(key, default)


class Plot:
    """Represents a single plot of land"""
    
    def __init__(self, plot_id: int):
        self.plot_id = plot_id
        self.crop_type = None  # 'tomato', 'blueberry', 'strawberry', 'cow', or None
        self.plant_time = None
        self.last_harvest_time = None
        self.total_harvested = 0
        self.ready_to_harvest = 0
        self.is_dead = False
        self.death_time = None
    
    def plant(self, crop_type: str, current_time: datetime):
        """Plant a crop or place a cow in this plot"""
        if self.crop_type is not None:
            return False
        self.crop_type = crop_type
        self.plant_time = current_time
        self.last_harvest_time = current_time
        self.total_harvested = 0
        self.ready_to_harvest = 0
        self.is_dead = False
        self.death_time = None
        return True
    
    def update(self, current_time: datetime, config: ConfigManager, equipment_level: int):
        """Update the plot status based on current time"""
        if self.crop_type is None or self.is_dead:
            return
        
        # Calculate productivity boost from equipment
        productivity_boost = 1 + (equipment_level - 1) * config.get('equipment_productivity_boost')
        
        # Get crop-specific parameters
        if self.crop_type == 'tomato':
            grow_time = timedelta(minutes=config.get('tomato_grow_time_minutes'))
            max_yield = int(config.get('tomato_lifetime_yield') * productivity_boost)
        elif self.crop_type == 'blueberry':
            grow_time = timedelta(minutes=config.get('blueberry_grow_time_minutes'))
            max_yield = int(config.get('blueberry_lifetime_yield') * productivity_boost)
        elif self.crop_type == 'strawberry':
            grow_time = timedelta(minutes=config.get('strawberry_grow_time_minutes'))
            max_yield = int(config.get('strawberry_lifetime_yield') * productivity_boost)
        elif self.crop_type == 'cow':
            grow_time = timedelta(minutes=config.get('cow_milk_time_minutes'))
            max_yield = int(config.get('cow_lifetime_yield') * productivity_boost)
        else:
            return
        
        # Calculate how many items should be ready
        time_since_last_harvest = current_time - self.last_harvest_time
        new_items = int(time_since_last_harvest / grow_time)
        
        # Add new items to ready_to_harvest
        if new_items > 0:
            remaining_capacity = max_yield - self.total_harvested - self.ready_to_harvest
            new_items = min(new_items, remaining_capacity)
            self.ready_to_harvest += new_items
            self.last_harvest_time += grow_time * new_items
        
        # Check if crop/animal has reached max yield
        if self.total_harvested + self.ready_to_harvest >= max_yield:
            if self.death_time is None:
                self.death_time = self.last_harvest_time + timedelta(minutes=config.get('spoil_time_minutes'))
            
            # Check if spoil time has passed
            if current_time >= self.death_time:
                self.is_dead = True
                self.ready_to_harvest = 0
    
    def harvest(self) -> int:
        """Harvest ready items from this plot"""
        if self.is_dead:
            return 0
        harvested = self.ready_to_harvest
        self.total_harvested += harvested
        self.ready_to_harvest = 0
        return harvested
    
    def clear(self):
        """Clear a dead plot, making it empty and ready for replanting"""
        if self.is_dead:
            self.crop_type = None
            self.plant_time = None
            self.last_harvest_time = None
            self.total_harvested = 0
            self.ready_to_harvest = 0
            self.is_dead = False
            self.death_time = None
            return True
        return False
    
    def get_time_to_next_harvest(self, current_time: datetime, config: ConfigManager) -> Optional[timedelta]:
        """Get time remaining until next harvest"""
        if self.crop_type is None or self.is_dead:
            return None
        
        if self.crop_type == 'tomato':
            grow_time = timedelta(minutes=config.get('tomato_grow_time_minutes'))
        elif self.crop_type == 'blueberry':
            grow_time = timedelta(minutes=config.get('blueberry_grow_time_minutes'))
        elif self.crop_type == 'strawberry':
            grow_time = timedelta(minutes=config.get('strawberry_grow_time_minutes'))
        elif self.crop_type == 'cow':
            grow_time = timedelta(minutes=config.get('cow_milk_time_minutes'))
        else:
            return None
        
        next_harvest_time = self.last_harvest_time + grow_time
        time_remaining = next_harvest_time - current_time
        
        return time_remaining if time_remaining > timedelta(0) else timedelta(0)
    
    def to_dict(self) -> dict:
        """Convert plot to dictionary for saving"""
        return {
            'plot_id': self.plot_id,
            'crop_type': self.crop_type,
            'plant_time': self.plant_time.isoformat() if self.plant_time else None,
            'last_harvest_time': self.last_harvest_time.isoformat() if self.last_harvest_time else None,
            'total_harvested': self.total_harvested,
            'ready_to_harvest': self.ready_to_harvest,
            'is_dead': self.is_dead,
            'death_time': self.death_time.isoformat() if self.death_time else None
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create plot from dictionary"""
        plot = cls(data['plot_id'])
        plot.crop_type = data['crop_type']
        plot.plant_time = datetime.fromisoformat(data['plant_time']) if data['plant_time'] else None
        plot.last_harvest_time = datetime.fromisoformat(data['last_harvest_time']) if data['last_harvest_time'] else None
        plot.total_harvested = data['total_harvested']
        plot.ready_to_harvest = data['ready_to_harvest']
        plot.is_dead = data['is_dead']
        plot.death_time = datetime.fromisoformat(data['death_time']) if data['death_time'] else None
        return plot


class Worker:
    """Represents a farm worker"""
    
    def __init__(self, worker_id: int):
        self.worker_id = worker_id
        self.is_busy = False
        self.task_type = None  # 'plant', 'harvest', 'milk'
        self.task_start_time = None
        self.task_target = None  # Plot or crop type
    
    def assign_task(self, task_type: str, target, current_time: datetime):
        """Assign a task to this worker"""
        if self.is_busy:
            return False
        self.is_busy = True
        self.task_type = task_type
        self.task_start_time = current_time
        self.task_target = target
        return True
    
    def update(self, current_time: datetime, config: ConfigManager) -> tuple:
        """Update worker status and return completed task if any"""
        if not self.is_busy:
            return None, None
        
        task_duration = timedelta(minutes=config.get('worker_action_time_minutes'))
        
        if current_time >= self.task_start_time + task_duration:
            # Task completed
            completed_task = (self.task_type, self.task_target)
            self.is_busy = False
            self.task_type = None
            self.task_start_time = None
            self.task_target = None
            return completed_task
        
        return None, None
    
    def get_time_remaining(self, current_time: datetime, config: ConfigManager) -> Optional[timedelta]:
        """Get time remaining for current task"""
        if not self.is_busy:
            return None
        
        task_duration = timedelta(minutes=config.get('worker_action_time_minutes'))
        end_time = self.task_start_time + task_duration
        time_remaining = end_time - current_time
        
        return time_remaining if time_remaining > timedelta(0) else timedelta(0)
    
    def to_dict(self) -> dict:
        """Convert worker to dictionary for saving"""
        return {
            'worker_id': self.worker_id,
            'is_busy': self.is_busy,
            'task_type': self.task_type,
            'task_start_time': self.task_start_time.isoformat() if self.task_start_time else None,
            'task_target': self.task_target
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create worker from dictionary"""
        worker = cls(data['worker_id'])
        worker.is_busy = data['is_busy']
        worker.task_type = data['task_type']
        worker.task_start_time = datetime.fromisoformat(data['task_start_time']) if data['task_start_time'] else None
        worker.task_target = data['task_target']
        return worker


class Farm:
    """Main farm management class"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.gold = config.get('starting_gold')
        self.equipment_level = config.get('starting_equipment_level')
        
        # Initialize plots
        self.plots = []
        for i in range(config.get('starting_plots')):
            self.plots.append(Plot(i))
        
        # Initialize workers
        self.workers = []
        for i in range(config.get('starting_workers')):
            self.workers.append(Worker(i))
        
        # Initialize inventory
        self.seeds = {
            'tomato': config.get('starting_tomato_seeds'),
            'blueberry': config.get('starting_blueberry_seeds'),
            'strawberry': config.get('starting_strawberry_seeds')
        }
        
        self.harvested = {
            'tomato': 0,
            'blueberry': 0,
            'strawberry': 0,
            'milk': 0
        }
        
        self.cows_available = config.get('starting_cows')
        
        self.last_update_time = datetime.now()
    
    def update(self):
        """Update all farm elements based on current time"""
        current_time = datetime.now()
        
        # Update all plots
        for plot in self.plots:
            plot.update(current_time, self.config, self.equipment_level)
        
        # Update all workers and process completed tasks
        for worker in self.workers:
            task_type, target = worker.update(current_time, self.config)
            if task_type:
                self._process_worker_task(task_type, target)
        
        # Auto-assign workers to tasks
        self._auto_assign_workers(current_time)
        
        self.last_update_time = current_time
    
    def _process_worker_task(self, task_type: str, target):
        """Process a completed worker task"""
        if task_type == 'plant':
            # Plant crop in the target plot
            if isinstance(target, tuple):
                plot_id, crop_type = target
                if plot_id < len(self.plots):
                    plot = self.plots[plot_id]
                    if crop_type == 'cow' and self.cows_available > 0:
                        plot.plant('cow', datetime.now())
                        self.cows_available -= 1
                    elif crop_type in self.seeds and self.seeds[crop_type] > 0:
                        plot.plant(crop_type, datetime.now())
                        self.seeds[crop_type] -= 1
        
        elif task_type == 'harvest':
            # Harvest from the target plot
            if isinstance(target, int) and target < len(self.plots):
                plot = self.plots[target]
                harvested = plot.harvest()
                if plot.crop_type in ['tomato', 'blueberry', 'strawberry']:
                    self.harvested[plot.crop_type] += harvested
                elif plot.crop_type == 'cow':
                    self.harvested['milk'] += harvested
    
    def _auto_assign_workers(self, current_time: datetime):
        """Automatically assign idle workers to tasks"""
        for worker in self.workers:
            if not worker.is_busy:
                # Priority 1: Harvest ready crops
                for plot in self.plots:
                    if plot.ready_to_harvest > 0:
                        worker.assign_task('harvest', plot.plot_id, current_time)
                        break
                
                # Priority 2: Plant seeds in empty plots
                if not worker.is_busy:
                    for plot in self.plots:
                        if plot.crop_type is None:
                            # Try to plant based on available resources
                            if self.seeds['tomato'] > 0:
                                worker.assign_task('plant', (plot.plot_id, 'tomato'), current_time)
                                break
                            elif self.seeds['blueberry'] > 0:
                                worker.assign_task('plant', (plot.plot_id, 'blueberry'), current_time)
                                break
                            elif self.seeds['strawberry'] > 0:
                                worker.assign_task('plant', (plot.plot_id, 'strawberry'), current_time)
                                break
                            elif self.cows_available > 0:
                                worker.assign_task('plant', (plot.plot_id, 'cow'), current_time)
                                break
    
    def plant_crop(self, crop_type: str, plot_id: int) -> bool:
        """Manually plant a crop in a specific plot"""
        if plot_id >= len(self.plots):
            return False
        
        plot = self.plots[plot_id]
        if plot.crop_type is not None:
            return False
        
        if crop_type == 'cow':
            if self.cows_available <= 0:
                return False
            self.cows_available -= 1
        else:
            if crop_type not in self.seeds or self.seeds[crop_type] <= 0:
                return False
            self.seeds[crop_type] -= 1
        
        return plot.plant(crop_type, datetime.now())
    
    def harvest_plot(self, plot_id: int) -> int:
        """Manually harvest from a specific plot"""
        if plot_id >= len(self.plots):
            return 0
        
        plot = self.plots[plot_id]
        harvested = plot.harvest()
        
        if plot.crop_type in ['tomato', 'blueberry', 'strawberry']:
            self.harvested[plot.crop_type] += harvested
        elif plot.crop_type == 'cow':
            self.harvested['milk'] += harvested
        
        return harvested
    
    def clear_dead_plot(self, plot_id: int) -> bool:
        """Clear a dead plot to make it available for replanting"""
        if plot_id >= len(self.plots):
            return False
        
        plot = self.plots[plot_id]
        return plot.clear()
    
    def sell_produce(self, produce_type: str, amount: int) -> int:
        """Sell harvested produce"""
        if produce_type not in self.harvested or self.harvested[produce_type] < amount:
            return 0
        
        price_map = {
            'tomato': self.config.get('tomato_sell_price'),
            'blueberry': self.config.get('blueberry_sell_price'),
            'strawberry': self.config.get('strawberry_sell_price'),
            'milk': self.config.get('milk_sell_price')
        }
        
        if produce_type not in price_map:
            return 0
        
        earned = amount * price_map[produce_type]
        self.harvested[produce_type] -= amount
        self.gold += earned
        return earned
    
    def buy_seeds(self, seed_type: str, amount: int = 1) -> bool:
        """Buy seeds from the shop"""
        if seed_type == 'strawberry':
            # Strawberries only sold in bundles
            bundle_size = int(self.config.get('strawberry_bundle_size'))
            bundle_cost = self.config.get('strawberry_bundle_cost')
            total_cost = bundle_cost * amount
            total_seeds = bundle_size * amount
            
            if self.gold >= total_cost:
                self.gold -= total_cost
                self.seeds['strawberry'] += total_seeds
                return True
        else:
            cost_map = {
                'tomato': self.config.get('tomato_seed_cost'),
                'blueberry': self.config.get('blueberry_seed_cost')
            }
            
            if seed_type not in cost_map:
                return False
            
            total_cost = cost_map[seed_type] * amount
            
            if self.gold >= total_cost:
                self.gold -= total_cost
                self.seeds[seed_type] += amount
                return True
        
        return False
    
    def buy_cow(self, amount: int = 1) -> bool:
        """Buy cows from the shop"""
        total_cost = self.config.get('cow_cost') * amount
        
        if self.gold >= total_cost:
            self.gold -= total_cost
            self.cows_available += amount
            return True
        
        return False
    
    def buy_plot(self) -> bool:
        """Buy a new plot of land"""
        cost = self.config.get('plot_cost')
        
        if self.gold >= cost:
            self.gold -= cost
            new_plot = Plot(len(self.plots))
            self.plots.append(new_plot)
            return True
        
        return False
    
    def hire_worker(self) -> bool:
        """Hire a new worker"""
        cost = self.config.get('worker_cost')
        
        if self.gold >= cost:
            self.gold -= cost
            new_worker = Worker(len(self.workers))
            self.workers.append(new_worker)
            return True
        
        return False
    
    def upgrade_equipment(self) -> bool:
        """Upgrade farm equipment"""
        cost = self.config.get('equipment_upgrade_cost')
        
        if self.gold >= cost:
            self.gold -= cost
            self.equipment_level += 1
            return True
        
        return False
    
    def get_empty_plots(self) -> List[Plot]:
        """Get list of empty plots"""
        return [p for p in self.plots if p.crop_type is None and not p.is_dead]
    
    def get_active_plots(self) -> List[Plot]:
        """Get list of active plots"""
        return [p for p in self.plots if p.crop_type is not None and not p.is_dead]
    
    def get_idle_workers(self) -> List[Worker]:
        """Get list of idle workers"""
        return [w for w in self.workers if not w.is_busy]
    
    def get_busy_workers(self) -> List[Worker]:
        """Get list of busy workers"""
        return [w for w in self.workers if w.is_busy]
    
    def save_game(self, filename: str = 'savegame.json'):
        """Save game state to file"""
        save_data = {
            'gold': self.gold,
            'equipment_level': self.equipment_level,
            'seeds': self.seeds,
            'harvested': self.harvested,
            'cows_available': self.cows_available,
            'last_update_time': self.last_update_time.isoformat(),
            'plots': [p.to_dict() for p in self.plots],
            'workers': [w.to_dict() for w in self.workers]
        }
        
        with open(filename, 'w') as f:
            json.dump(save_data, f, indent=2)
    
    @classmethod
    def load_game(cls, config: ConfigManager, filename: str = 'savegame.json'):
        """Load game state from file"""
        try:
            with open(filename, 'r') as f:
                save_data = json.load(f)
            
            farm = cls(config)
            farm.gold = save_data['gold']
            farm.equipment_level = save_data['equipment_level']
            farm.seeds = save_data['seeds']
            farm.harvested = save_data['harvested']
            farm.cows_available = save_data['cows_available']
            farm.last_update_time = datetime.fromisoformat(save_data['last_update_time'])
            
            farm.plots = [Plot.from_dict(p) for p in save_data['plots']]
            farm.workers = [Worker.from_dict(w) for w in save_data['workers']]
            
            return farm
        except FileNotFoundError:
            return None
