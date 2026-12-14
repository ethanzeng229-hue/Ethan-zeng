import random
from dataclasses import dataclass

print("GAME1")


@dataclass
class Fighter:
  name: str
  hp: int = 100
  stamina: int = 100
  blocking: bool = False
  missed_last: bool = False

  def recover_stamina(self, amount: int = 12) -> None:
    self.stamina = min(100, self.stamina + amount)


MOVES = {
    "jab": {"stamina": 8, "accuracy": 0.90, "damage": 8, "stamina_drain": 4},
    "bodyshot": {
        "stamina": 14,
        "accuracy": 0.75,
        "damage": 11,
        "stamina_drain": 12,
    },
    "hook": {"stamina": 22, "accuracy": 0.58, "damage": 20, "stamina_drain": 6},
}


def resolve_turn(attacker: Fighter, defender: Fighter, action: str) -> None:
  attacker.blocking = False
  if action == "block":
    attacker.blocking = True
    attacker.recover_stamina(18)
    attacker.missed_last = False
    print(
        f"{attacker.name} raises a tight guard and recovers stamina"
        f" ({attacker.stamina} STA)."
    )
    return

  move = MOVES[action]
  if attacker.stamina < move["stamina"]:
    print(
        f"{attacker.name} is too gassed for a {action} and throws a weak feint!"
    )
    attacker.recover_stamina(10)
    attacker.missed_last = True
    return

  attacker.stamina -= move["stamina"]
  hit_chance = move["accuracy"] * (0.65 if defender.blocking else 1.0)
  if random.random() > hit_chance:
    attacker.missed_last = True
    print(f"{attacker.name} throws a {action} and MISSES!")
    return

  counter_mult = 1.5 if defender.missed_last else 1.0
  block_mult = 0.35 if defender.blocking else 1.0
  stamina_mult = 0.6 if attacker.stamina < 25 else 1.0

  final_damage = max(
      1, int(move["damage"] * counter_mult * block_mult * stamina_mult)
  )
  defender.hp = max(0, defender.hp - final_damage)
  defender.stamina = max(0, defender.stamina - move["stamina_drain"])
  attacker.missed_last = False

  tag = (
      " (COUNTER!)"
      if counter_mult > 1.0
      else (" (BLOCKED)" if defender.blocking else "")
  )
  print(
      f"{attacker.name} lands a {action}{tag} for {final_damage} DMG! "
      f"[{defender.name}: {defender.hp} HP, {defender.stamina} STA]"
  )


def get_player_action(player: Fighter) -> str:
  valid_actions = ["jab", "bodyshot", "hook", "block"]
  print(
      "\nAvailable moves: [1] jab (8 STA) | [2] bodyshot (14 STA) | [3] hook"
      " (22 STA) | [4] block (+18 STA)"
  )

  while True:
    choice = input(f"{player.name}, choose your move: ").strip().lower()
    if choice in ["1", "jab"]:
      return "jab"
    elif choice in ["2", "bodyshot"]:
      return "bodyshot"
    elif choice in ["3", "hook"]:
      return "hook"
    elif choice in ["4", "block"]:
      return "block"
    print("Invalid move. Type the move name or number (1-4).")


def get_cpu_action(cpu: Fighter, opponent: Fighter) -> str:
  # Smart AI: blocks if low on stamina, otherwise picks an affordable move
  if cpu.stamina < 14:
    return "block"
  affordable = [m for m, stats in MOVES.items() if cpu.stamina >= stats["stamina"]]
  return random.choice(affordable + ["block"])


def play_bout(rounds: int = 3, turns_per_round: int = 5) -> None:
  p1_name = input("Enter your fighter's name (or press Enter for Player 1): ").strip() or "Player 1"
  mode = input("Play against [1] CPU or [2] Local Player 2? ").strip()
  is_pvp = mode == "2"

  p2_name = "Fighter B (CPU)"
  if is_pvp:
    p2_name = input("Enter Player 2's name: ").strip() or "Player 2"

  p1 = Fighter(p1_name)
  p2 = Fighter(p2_name)

  for r in range(1, rounds + 1):
    print(f"\n================ ROUND {r} ================")
    for turn in range(1, turns_per_round + 1):
      if p1.hp <= 0 or p2.hp <= 0:
        break

      print(f"\n--- Turn {turn}/{turns_per_round} ---")
      print(f"{p1.name}: {p1.hp} HP | {p1.stamina} STA")
      print(f"{p2.name}: {p2.hp} HP | {p2.stamina} STA")

      # Player 1 Turn
      p1_action = get_player_action(p1)
      resolve_turn(p1, p2, p1_action)
      if p2.hp <= 0:
        break

      # Player 2 / CPU Turn
      if is_pvp:
        p2_action = get_player_action(p2)
      else:
        p2_action = get_cpu_action(p2, p1)
      resolve_turn(p2, p1, p2_action)

      # End of turn stamina recovery
      p1.recover_stamina(5)
      p2.recover_stamina(5)

    if p1.hp <= 0 or p2.hp <= 0:
      break

    # Between-round recovery
    p1.recover_stamina(15)
    p2.recover_stamina(15)
    print(f"\nBell rings! Both fighters rest and recover 15 stamina.")

  print("\n================ RESULT ================")
  if p1.hp > p2.hp:
    print(f"🏆 {p1.name} wins! ({p1.hp} HP vs {p2.hp} HP)")
  elif p2.hp > p1.hp:
    print(f"🏆 {p2.name} wins! ({p2.hp} HP vs {p1.hp} HP)")
  else:
    print("🤝 It's a Draw!")


if __name__ == "__main__":
  play_bout()
  
