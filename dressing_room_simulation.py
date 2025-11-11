#!/usr/bin/env python3
"""
Unit 6 Assignment: Clothing Store Dressing Room Simulation
Author: Andres Camacho
Course: IN450 Advanced Software Development
Description: Simulates customers using dressing rooms with thread synchronization
"""

import threading
import time
import random
from datetime import datetime
import statistics


class DressingRooms:
    """Manages dressing room availability using semaphores"""
    
    def __init__(self, num_rooms=3):
        """
        Initialize dressing rooms with semaphore for synchronization
        
        Args:
            num_rooms (int): Number of available dressing rooms, defaults to 3
        """
        self.num_rooms = num_rooms
        self.semaphore = threading.Semaphore(num_rooms)
        self.lock = threading.Lock()
        self.rooms_in_use = 0
        
    def request_room(self):
        """Customer requests access to a dressing room (blocks if none available)"""
        self.semaphore.acquire()
        with self.lock:
            self.rooms_in_use += 1
            
    def release_room(self):
        """Customer releases the dressing room"""
        with self.lock:
            self.rooms_in_use -= 1
        self.semaphore.release()


class Customer(threading.Thread):
    """Customer thread that tries on clothes in a dressing room"""
    
    def __init__(self, customer_id, dressing_rooms, num_items=0):
        """
        Initialize a customer
        
        Args:
            customer_id (int): Unique customer identifier
            dressing_rooms (DressingRooms): Reference to the dressing room manager
            num_items (int): Number of items to try (0 = random between 1-6)
        """
        super().__init__()
        self.customer_id = customer_id
        self.dressing_rooms = dressing_rooms
        
        # Determine number of items
        if num_items == 0:
            self.num_items = random.randint(1, 6)
        else:
            # Allow testing with more than 6 items if specified
            self.num_items = min(num_items, 20) if num_items > 0 else random.randint(1, 6)
            
        self.wait_start = None
        self.wait_end = None
        self.room_time = 0
        self.total_time = 0
        
    def run(self):
        """Main customer behavior - wait for room, try on clothes, release room"""
        start_time = time.time()
        
        # Record when customer starts waiting
        self.wait_start = time.time()
        print(f"Customer {self.customer_id} waiting for room (has {self.num_items} items)")
        
        # Request a dressing room (blocks until available)
        self.dressing_rooms.request_room()
        
        # Record when customer gets room
        self.wait_end = time.time()
        wait_time = self.wait_end - self.wait_start
        print(f"Customer {self.customer_id} got a room after {wait_time:.2f} seconds")
        
        # Try on each item (1-3 minutes per item, simulated as 0.1-0.3 seconds)
        room_start = time.time()
        for item in range(self.num_items):
            try_on_time = random.uniform(0.1, 0.3)  # Simulating 1-3 minutes as 0.1-0.3 seconds
            time.sleep(try_on_time)
            
        # Calculate room usage time
        self.room_time = time.time() - room_start
        
        # Release the dressing room
        self.dressing_rooms.release_room()
        print(f"Customer {self.customer_id} done, used room for {self.room_time:.2f} seconds")
        
        # Calculate total time
        self.total_time = time.time() - start_time


class Scenario:
    """Manages and runs a simulation scenario"""
    
    def __init__(self, scenario_num, num_rooms, num_customers, num_items=0):
        """
        Initialize a scenario
        
        Args:
            scenario_num (int): Scenario identifier
            num_rooms (int): Number of dressing rooms
            num_customers (int): Number of customers
            num_items (int): Number of items per customer (0 = random)
        """
        self.scenario_num = scenario_num
        self.num_rooms = num_rooms
        self.num_customers = num_customers
        self.num_items = num_items
        self.dressing_rooms = DressingRooms(num_rooms)
        self.customers = []
        self.start_time = None
        self.end_time = None
        
    def run(self):
        """Execute the scenario"""
        print(f"\n{'='*60}")
        print(f"SCENARIO {self.scenario_num}: {self.num_customers} customers, {self.num_rooms} dressing rooms")
        print(f"Items per customer: {'Random (1-6)' if self.num_items == 0 else self.num_items}")
        print(f"{'='*60}\n")
        
        # Record start time
        self.start_time = time.time()
        
        # Create and start all customer threads
        for i in range(self.num_customers):
            customer = Customer(i + 1, self.dressing_rooms, self.num_items)
            self.customers.append(customer)
            customer.start()
            # Small delay to simulate customers arriving
            time.sleep(random.uniform(0.01, 0.05))
        
        # Wait for all customers to finish
        for customer in self.customers:
            customer.join()
        
        # Record end time
        self.end_time = time.time()
        
        # Display results
        self.display_results()
        
    def display_results(self):
        """Calculate and display scenario statistics"""
        elapsed_time = self.end_time - self.start_time
        
        # Calculate statistics
        all_items = [c.num_items for c in self.customers]
        avg_items = statistics.mean(all_items)
        
        all_room_times = [c.room_time for c in self.customers]
        avg_room_time = statistics.mean(all_room_times)
        
        all_wait_times = [(c.wait_end - c.wait_start) for c in self.customers]
        avg_wait_time = statistics.mean(all_wait_times)
        max_wait_time = max(all_wait_times)
        
        print(f"\n{'-'*40}")
        print(f"SCENARIO {self.scenario_num} RESULTS")
        print(f"{'-'*40}")
        print(f"Total elapsed time: {elapsed_time:.2f} seconds")
        print(f"Number of customers: {self.num_customers}")
        print(f"Number of dressing rooms: {self.num_rooms}")
        print(f"Average items per customer: {avg_items:.2f}")
        print(f"Average room usage time: {avg_room_time:.2f} seconds")
        print(f"Average wait time: {avg_wait_time:.2f} seconds")
        print(f"Maximum wait time: {max_wait_time:.2f} seconds")
        print(f"Efficiency ratio: {(avg_room_time / (avg_room_time + avg_wait_time)) * 100:.1f}%")
        print(f"{'-'*40}\n")
        
        return {
            'scenario': self.scenario_num,
            'elapsed_time': elapsed_time,
            'num_customers': self.num_customers,
            'num_rooms': self.num_rooms,
            'avg_items': avg_items,
            'avg_room_time': avg_room_time,
            'avg_wait_time': avg_wait_time,
            'max_wait_time': max_wait_time
        }


def main():
    """Main function to run the simulation"""
    print("Clothing Store Dressing Room Simulation")
    print("=" * 60)
    
    # Interactive mode
    mode = input("Run automated test scenarios (a) or custom scenario (c)? [a/c]: ").lower()
    
    if mode == 'c':
        # Custom scenario
        num_rooms = int(input("Enter number of dressing rooms: "))
        num_customers = int(input("Enter number of customers: "))
        num_items = int(input("Enter number of items per customer (0 for random): "))
        
        scenario = Scenario(1, num_rooms, num_customers, num_items)
        scenario.run()
    else:
        # Run the three required test scenarios
        print("\nRunning automated test scenarios...")
        
        # Scenario 1: 10 customers with default 3 rooms
        scenario1 = Scenario(1, num_rooms=3, num_customers=10, num_items=0)
        scenario1.run()
        
        time.sleep(2)  # Brief pause between scenarios
        
        # Scenario 2: 20 customers with 3 rooms
        scenario2 = Scenario(2, num_rooms=3, num_customers=20, num_items=0)
        scenario2.run()
        
        time.sleep(2)
        
        # Scenario 3: 20 customers with 5 rooms (showing impact of more resources)
        scenario3 = Scenario(3, num_rooms=5, num_customers=20, num_items=0)
        scenario3.run()
        
        # Summary comparison
        print("\n" + "="*60)
        print("SCENARIO COMPARISON SUMMARY")
        print("="*60)
        print(f"{'Scenario':<10} {'Customers':<10} {'Rooms':<10} {'Avg Wait':<12} {'Total Time':<12}")
        print("-"*60)
        
        # Note: In a real implementation, we'd store these results
        print("See individual scenario results above for detailed metrics")
        print("\nKey Findings:")
        print("- More rooms significantly reduces wait times")
        print("- Total simulation time decreases with more resources")
        print("- Customer satisfaction improves with reduced wait times")


if __name__ == "__main__":
    main()