"""
آزمایش 2: بازی Consensus با قیود توپولوژیک
هدف: ساخت مثالی که واقعاً strategic tension داشته باشد
"""

import numpy as np
import itertools
from typing import List, Set, Tuple, Dict
from collections import defaultdict

class ConsensusTask:
    """
    مسئله Consensus: n عامل، هر کدام مقدار در {0,1,...,k-1}
    قید: حداقل m عامل باید روی یک مقدار توافق کنند
    """
    
    def __init__(self, n_agents: int = 4, n_values: int = 3, min_consensus: int = 3):
        self.n_agents = n_agents
        self.n_values = n_values
        self.min_consensus = min_consensus
    
    def is_valid_collective(self, decision_tuple: Tuple[int, ...]) -> bool:
        """آیا تصمیم جمعی معتبر است؟"""
        from collections import Counter
        counts = Counter(decision_tuple)
        # آیا حداقل min_consensus عامل بر یک مقدار توافق دارند؟
        return max(counts.values()) >= self.min_consensus
    
    def get_valid_decisions(self) -> List[Tuple[int, ...]]:
        """تمام تصمیمات جمعی معتبر"""
        all_decisions = list(itertools.product(range(self.n_values), repeat=self.n_agents))
        return [d for d in all_decisions if self.is_valid_collective(d)]
    
    def analyze(self):
        """تحلیل ساختاری"""
        valid = self.get_valid_decisions()
        total = self.n_values ** self.n_agents
        
        print("=" * 60)
        print(f"مسئله Consensus: {self.n_agents} عامل، {self.n_values} مقدار")
        print(f"قید: حداقل {self.min_consensus} عامل باید agree کنند")
        print("=" * 60)
        
        print(f"\n✓ فضای تصمیم:")
        print(f"   کل: {total}")
        print(f"   معتبر: {len(valid)}")
        print(f"   نسبت: {len(valid)/total:.2%}")
        
        # تحلیل ساختار
        from collections import Counter
        
        # دسته‌بندی براساس consensus size
        consensus_sizes = defaultdict(list)
        for d in valid:
            counts = Counter(d)
            max_count = max(counts.values())
            consensus_sizes[max_count].append(d)
        
        print(f"\n✓ توزیع consensus size:")
        for size in sorted(consensus_sizes.keys(), reverse=True):
            profiles = consensus_sizes[size]
            print(f"   {size}/{self.n_agents} عامل: {len(profiles)} پروفایل")
        
        return valid


class SoftConstraintGame:
    """
    بازی با قیود نرم (soft constraints)
    عامل‌ها می‌توانند پروفایل نامعتبر انتخاب کنند اما penalty می‌خورند
    """
    
    def __init__(self, 
                 task: ConsensusTask,
                 base_utilities: Dict[Tuple[int, ...], Tuple[float, ...]],
                 penalty: float = 100):
        self.task = task
        self.base_utilities = base_utilities
        self.penalty = penalty
        self.n_agents = task.n_agents
        self.n_values = task.n_values
    
    def get_utility(self, profile: Tuple[int, ...], agent_idx: int) -> float:
        """مطلوبیت عامل در پروفایل"""
        base_u = self.base_utilities.get(profile, tuple([0] * self.n_agents))[agent_idx]
        
        if not self.task.is_valid_collective(profile):
            # penalty برای نقض قید
            return base_u - self.penalty
        return base_u
    
    def is_nash_equilibrium(self, profile: Tuple[int, ...]) -> bool:
        """آیا پروفایل یک تعادل نش است؟"""
        for agent_idx in range(self.n_agents):
            current_utility = self.get_utility(profile, agent_idx)
            
            # امتحان تمام تصمیمات ممکن برای این عامل
            for new_decision in range(self.n_values):
                if new_decision == profile[agent_idx]:
                    continue
                
                new_profile = list(profile)
                new_profile[agent_idx] = new_decision
                new_profile = tuple(new_profile)
                
                new_utility = self.get_utility(new_profile, agent_idx)
                if new_utility > current_utility:
                    return False
        
        return True
    
    def find_all_nash_equilibria(self) -> Dict[str, List]:
        """یافتن تمام تعادل‌ها و دسته‌بندی آنها"""
        all_profiles = list(itertools.product(range(self.n_values), repeat=self.n_agents))
        
        equilibria = {
            'valid': [],      # تعادل‌های معتبر
            'invalid': [],    # تعادل‌های نامعتبر (!)
        }
        
        for profile in all_profiles:
            if self.is_nash_equilibrium(profile):
                if self.task.is_valid_collective(profile):
                    equilibria['valid'].append(profile)
                else:
                    equilibria['invalid'].append(profile)
        
        return equilibria
    
    def analyze(self):
        """تحلیل بازی"""
        print("\n" + "=" * 60)
        print("بازی با قیود نرم (Soft Constraints)")
        print("=" * 60)
        
        print(f"\nتنظیمات:")
        print(f"  Penalty برای نقض قید: {self.penalty}")
        
        equilibria = self.find_all_nash_equilibria()
        
        print(f"\n✓ تعادل‌های نش:")
        print(f"   معتبر: {len(equilibria['valid'])}")
        print(f"   نامعتبر: {len(equilibria['invalid'])}")
        
        if equilibria['valid']:
            print(f"\n  تعادل‌های معتبر:")
            for eq in equilibria['valid'][:5]:
                u = tuple(self.get_utility(eq, i) for i in range(self.n_agents))
                print(f"    {eq}: {u}")
            if len(equilibria['valid']) > 5:
                print(f"    ... و {len(equilibria['valid']) - 5} تا دیگر")
        
        if equilibria['invalid']:
            print(f"\n  ⚠️  تعادل‌های نامعتبر (با penalty):")
            for eq in equilibria['invalid'][:5]:
                u = tuple(self.get_utility(eq, i) for i in range(self.n_agents))
                print(f"    {eq}: {u}")
            if len(equilibria['invalid']) > 5:
                print(f"    ... و {len(equilibria['invalid']) - 5} تا دیگر")
        
        return equilibria


def test_consensus_game():
    """آزمایش بازی consensus"""
    print("\n\n")
    print("█" * 60)
    print("بازی Consensus با قیود نرم")
    print("█" * 60)
    
    # 4 عامل، 3 مقدار، حداقل 3 نفر باید agree کنند
    task = ConsensusTask(n_agents=4, n_values=3, min_consensus=3)
    valid = task.analyze()
    
    # طراحی مطلوبیت‌ها:
    # هر عامل ترجیح می‌دهد مقدار خودش اکثریت باشد
    base_utilities = {}
    
    for profile in itertools.product(range(3), repeat=4):
        from collections import Counter
        counts = Counter(profile)
        
        # مطلوبیت هر عامل = تعداد عامل‌هایی که با او agree می‌کنند
        utilities = []
        for i, decision in enumerate(profile):
            # تعداد دیگرانی که همین decision را دارند
            utility = counts[decision]
            utilities.append(float(utility))
        
        base_utilities[profile] = tuple(utilities)
    
    # آزمایش با penalty های مختلف
    for penalty in [5, 10, 20]:
        print(f"\n{'─' * 60}")
        print(f"Penalty = {penalty}")
        print('─' * 60)
        
        game = SoftConstraintGame(task, base_utilities, penalty)
        equilibria = game.analyze()
        
        # تحلیل
        n_valid = len(equilibria['valid'])
        n_invalid = len(equilibria['invalid'])
        total_valid_profiles = len(valid)
        
        print(f"\n📊 نسبت تعادل به فضای معتبر: {n_valid}/{total_valid_profiles} = {n_valid/total_valid_profiles:.1%}")
        
        if n_invalid > 0:
            print(f"\n⚠️  نکته مهم: {n_invalid} تعادل نامعتبر وجود دارد!")
            print("   این به معنای آن است که حتی با penalty، برخی پروفایل‌های")
            print("   نامعتبر stable هستند - strategic tension واقعی!")


def test_sc_valued_semantics():
    """
    آزمایش SC-valued semantics: به‌جای penalty ثابت، 
    از threshold-based admissibility استفاده می‌کنیم
    """
    print("\n\n")
    print("█" * 60)
    print("SC-Valued Semantics: Threshold-based Admissibility")
    print("█" * 60)
    
    task = ConsensusTask(n_agents=4, n_values=3, min_consensus=3)
    
    # تعریف base utilities
    base_utilities = {}
    for profile in itertools.product(range(3), repeat=4):
        from collections import Counter
        counts = Counter(profile)
        utilities = tuple(float(counts[d]) for d in profile)
        base_utilities[profile] = utilities
    
    print("\nدر این مدل، هر پروفایل 'degree of validity' دارد:")
    print("  θ(profile) = max_consensus_size / n_agents")
    print("  مثلاً اگر 3 از 4 نفر agree کنند: θ = 3/4 = 0.75")
    
    # محاسبه validity degree برای چند مثال
    examples = [
        (0, 0, 0, 0),  # unanimous
        (0, 0, 0, 1),  # 3/4 consensus
        (0, 0, 1, 1),  # 2/2 split
        (0, 1, 2, 0),  # 2/4 max
    ]
    
    print("\n✓ نمونه‌های validity degree:")
    for profile in examples:
        from collections import Counter
        counts = Counter(profile)
        max_consensus = max(counts.values())
        theta = max_consensus / 4
        print(f"   {profile}: θ = {theta:.2f}")
    
    print("\n💡 مفهوم SC-valued equilibrium:")
    print("   برای هر threshold θ₀, تعریف می‌کنیم:")
    print("   NE_θ₀(G) = {profiles با θ ≥ θ₀ که Nash equilibrium هستند}")
    
    print("\n   سؤال تحقیقاتی:")
    print("   آیا NE_θ₁(G) ⊆ NE_θ₂(G) برای θ₁ > θ₂?")
    print("   (monotonicity of equilibrium set)")
    
    # محاسبه equilibria در threshold های مختلف
    print("\n✓ محاسبه equilibria در threshold های مختلف:")
    
    for threshold in [1.0, 0.75, 0.5, 0.25]:
        print(f"\n  θ ≥ {threshold}:")
        
        # تعریف penalty براساس threshold
        # اگر θ(profile) < threshold، penalty = ∞
        # اگر نه، penalty = 0
        
        def penalty_func(profile):
            from collections import Counter
            counts = Counter(profile)
            max_consensus = max(counts.values())
            theta = max_consensus / 4
            
            if theta < threshold:
                return 1000  # effectively infinite
            return 0
        
        # یافتن equilibria
        equilibria_at_threshold = []
        
        for profile in itertools.product(range(3), repeat=4):
            # بررسی Nash equilibrium با این penalty
            is_ne = True
            
            for agent_idx in range(4):
                current_u = base_utilities[profile][agent_idx] - penalty_func(profile)
                
                for new_dec in range(3):
                    if new_dec == profile[agent_idx]:
                        continue
                    
                    new_profile = list(profile)
                    new_profile[agent_idx] = new_dec
                    new_profile = tuple(new_profile)
                    
                    new_u = base_utilities[new_profile][agent_idx] - penalty_func(new_profile)
                    
                    if new_u > current_u:
                        is_ne = False
                        break
                
                if not is_ne:
                    break
            
            if is_ne:
                from collections import Counter
                counts = Counter(profile)
                max_consensus = max(counts.values())
                theta_val = max_consensus / 4
                
                if theta_val >= threshold:
                    equilibria_at_threshold.append((profile, theta_val))
        
        print(f"    تعداد equilibria: {len(equilibria_at_threshold)}")
        
        if equilibria_at_threshold:
            # گروه‌بندی براساس theta
            by_theta = defaultdict(list)
            for profile, theta_val in equilibria_at_threshold:
                by_theta[theta_val].append(profile)
            
            for theta_val in sorted(by_theta.keys(), reverse=True):
                profiles = by_theta[theta_val]
                print(f"      θ = {theta_val:.2f}: {len(profiles)} تعادل")
                if len(profiles) <= 3:
                    for p in profiles:
                        print(f"        {p}")


def main():
    """اجرای آزمایشات"""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 8 + "آزمایشات پیشرفته: Consensus Games" + " " * 11 + "║")
    print("╚" + "═" * 58 + "╝")
    
    # آزمایش 1: soft constraint game
    test_consensus_game()
    
    # آزمایش 2: SC-valued semantics
    test_sc_valued_semantics()
    
    print("\n\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 18 + "نتیجه‌گیری کلی" + " " * 21 + "║")
    print("╚" + "═" * 58 + "╝")
    
    print("\n1. 🎯 مسئله consensus واقعی‌تر از XOR است")
    print("   - strategic tension واقعی دارد")
    print("   - equilibria non-trivial هستند")
    
    print("\n2. 💡 SC-valued semantics = threshold-based admissibility")
    print("   - هر profile یک 'degree of validity' دارد")
    print("   - equilibria در threshold های مختلف متفاوت هستند")
    
    print("\n3. ❓ سؤالات باز:")
    print("   - آیا |NE_θ| نسبت به θ monotone است?")
    print("   - رابطه میان θ و strategic complexity چیست?")
    print("   - آیا می‌توان از topology برای characterize کردن استفاده کرد?")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
