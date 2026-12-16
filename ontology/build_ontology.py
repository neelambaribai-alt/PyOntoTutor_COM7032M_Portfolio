"""Builds and validates the Protégé-compatible OWL 2 ontology for the Python Control Flow & Functions ITS."""

from __future__ import annotations

import json
import os
from pathlib import Path

from owlready2 import (
    AllDisjoint,
    DataProperty,
    FunctionalProperty,
    ObjectProperty,
    Thing,
    TransitiveProperty,
    get_ontology,
    sync_reasoner_hermit,
)

ONTOLOGY_IRI = "http://yorksj.ac.uk/com7032m/python-its-ontology.owl"
DEFAULT_OUTPUT_PATH = Path(__file__).resolve().parent / "python_tutor_ontology.owl"


def create_ontology(output_path: Path = DEFAULT_OUTPUT_PATH) -> Path:
    """Create the complete OWL 2 ontology, run HermiT reasoner verification, and save RDF/XML."""
    if output_path.exists():
        output_path.unlink()

    onto = get_ontology(ONTOLOGY_IRI)

    with onto:
        # ------------------------------------------------------------------
        # 1. Core Domain Class Hierarchy
        # ------------------------------------------------------------------
        class DomainEntity(Thing):
            """Top-level domain concept for the Python Programming ITS."""

        class ProgrammingTopic(DomainEntity):
            """Curriculum topic covering Python control flow and functions."""

        class ConditionalTopic(ProgrammingTopic):
            """Topics focused on branching and boolean logic."""

        class LoopTopic(ProgrammingTopic):
            """Topics focused on definite and indefinite iteration."""

        class FunctionTopic(ProgrammingTopic):
            """Topics focused on function definition, scope, and recursion."""

        class ProgrammingConstruct(DomainEntity):
            """Concrete Python language constructs taught by the tutor."""

        class BranchingConstruct(ProgrammingConstruct):
            """Conditional syntax constructs such as if, elif, and else."""

        class IterationConstruct(ProgrammingConstruct):
            """Looping syntax constructs such as for, while, break, and continue."""

        class FunctionConstruct(ProgrammingConstruct):
            """Function syntax constructs such as def, return, and scope rules."""

        class DifficultyLevel(DomainEntity):
            """Pedagogical difficulty tier for topics and assessment items."""

        class BeginnerLevel(DifficultyLevel):
            """Entry-level programming concepts."""

        class IntermediateLevel(DifficultyLevel):
            """Multi-step control flow and modular decomposition concepts."""

        class AdvancedLevel(DifficultyLevel):
            """Scope, side effects, and recursive reasoning concepts."""

        class Misconception(DomainEntity):
            """Documented novice programmer misconception or bug pattern."""

        class SyntaxMisconception(Misconception):
            """Misunderstanding of Python syntax or operator semantics."""

        class LogicMisconception(Misconception):
            """Flawed mental model of execution order or boolean branching."""

        class BoundaryMisconception(Misconception):
            """Off-by-one, range endpoint, or termination condition error."""

        class ScopeMisconception(Misconception):
            """Misunderstanding of variable lifetime, binding, or return values."""

        class HintStrategy(DomainEntity):
            """Pedagogical scaffolding strategy linked to misconceptions."""

        class ConceptualHintStrategy(HintStrategy):
            """Clarifies the underlying rule or mental model without giving the answer."""

        class TraceHintStrategy(HintStrategy):
            """Guides the learner to trace execution line-by-line and track state."""

        class WorkedExampleHintStrategy(HintStrategy):
            """Provides a parallel mini-example demonstrating the correct pattern."""

        class AssessmentItem(DomainEntity):
            """Diagnostic question or code-tracing task bound to a topic."""

        class CodeTracingItem(AssessmentItem):
            """Learner predicts exact output or execution state of Python code."""

        class BugDiagnosisItem(AssessmentItem):
            """Learner identifies why a Python snippet fails or behaves unexpectedly."""

        class ConceptCheckItem(AssessmentItem):
            """Learner applies conceptual rules for Python constructs."""

        class LearningPathway(DomainEntity):
            """Adaptive instructional pathway prescribed by the ITS."""

        class RemedialPathway(LearningPathway):
            """Focused scaffolding pathway revisiting prerequisite topics."""

        class StandardPathway(LearningPathway):
            """Balanced progressive pathway through core topics."""

        class AcceleratedPathway(LearningPathway):
            """Fast-track pathway unlocking intermediate and advanced tasks."""

        # ------------------------------------------------------------------
        # 2. Object Properties (with domains, ranges, inverse & transitivity)
        # ------------------------------------------------------------------
        class hasPrerequisite(ObjectProperty, TransitiveProperty):
            """Transitive prerequisite dependency between programming topics."""
            domain = [ProgrammingTopic]
            range = [ProgrammingTopic]

        class isPrerequisiteOf(ObjectProperty):
            """Inverse of hasPrerequisite linking foundational to dependent topics."""
            domain = [ProgrammingTopic]
            range = [ProgrammingTopic]
            inverse_property = hasPrerequisite

        class coversTopic(ObjectProperty, FunctionalProperty):
            """Links an assessment item to the exact topic it evaluates."""
            domain = [AssessmentItem]
            range = [ProgrammingTopic]

        class hasDifficulty(ObjectProperty, FunctionalProperty):
            """Links a topic or assessment item to its pedagogical difficulty."""
            domain = [DomainEntity]
            range = [DifficultyLevel]

        class targetsConstruct(ObjectProperty):
            """Links a topic to the Python language constructs it covers."""
            domain = [ProgrammingTopic]
            range = [ProgrammingConstruct]

        class diagnosesMisconception(ObjectProperty):
            """Links an assessment item to misconceptions its distractors reveal."""
            domain = [AssessmentItem]
            range = [Misconception]

        class isMisconceptionOfTopic(ObjectProperty, FunctionalProperty):
            """Links a misconception to its primary programming topic."""
            domain = [Misconception]
            range = [ProgrammingTopic]

        class hasRecommendedHint(ObjectProperty):
            """Links a misconception to pedagogical hint strategies."""
            domain = [Misconception]
            range = [HintStrategy]

        class requiresRemediationTopic(ObjectProperty):
            """Topic recommended for revision when a misconception recurs."""
            domain = [Misconception]
            range = [ProgrammingTopic]

        # ------------------------------------------------------------------
        # 3. Data Properties
        # ------------------------------------------------------------------
        class hasTitle(DataProperty, FunctionalProperty):
            domain = [DomainEntity]
            range = [str]

        class hasDescription(DataProperty, FunctionalProperty):
            domain = [DomainEntity]
            range = [str]

        class hasConceptSummary(DataProperty, FunctionalProperty):
            domain = [ProgrammingTopic]
            range = [str]

        class hasOrderIndex(DataProperty, FunctionalProperty):
            domain = [ProgrammingTopic]
            range = [int]

        class hasMasteryThreshold(DataProperty, FunctionalProperty):
            domain = [ProgrammingTopic]
            range = [float]

        class hasCodeSnippet(DataProperty, FunctionalProperty):
            domain = [AssessmentItem]
            range = [str]

        class hasPromptText(DataProperty, FunctionalProperty):
            domain = [AssessmentItem]
            range = [str]

        class hasExpectedAnswer(DataProperty, FunctionalProperty):
            domain = [AssessmentItem]
            range = [str]

        class hasOptionsJson(DataProperty, FunctionalProperty):
            domain = [AssessmentItem]
            range = [str]

        class hasCorrectExplanation(DataProperty, FunctionalProperty):
            domain = [AssessmentItem]
            range = [str]

        class hasMisconceptionPattern(DataProperty, FunctionalProperty):
            domain = [Misconception]
            range = [str]

        class hasHintStep1(DataProperty, FunctionalProperty):
            domain = [Misconception]
            range = [str]

        class hasHintStep2(DataProperty, FunctionalProperty):
            domain = [Misconception]
            range = [str]

        class hasHintStep3(DataProperty, FunctionalProperty):
            domain = [Misconception]
            range = [str]

        class hasReasoningRule(DataProperty, FunctionalProperty):
            domain = [Misconception]
            range = [str]

        class hasSyntaxTemplate(DataProperty, FunctionalProperty):
            domain = [ProgrammingConstruct]
            range = [str]

        # ------------------------------------------------------------------
        # 4. OWL Constraints, Disjointness & Defined Equivalent Classes
        # ------------------------------------------------------------------
        AllDisjoint([ConditionalTopic, LoopTopic, FunctionTopic])
        AllDisjoint([BranchingConstruct, IterationConstruct, FunctionConstruct])
        AllDisjoint([BeginnerLevel, IntermediateLevel, AdvancedLevel])
        AllDisjoint(
            [
                SyntaxMisconception,
                LogicMisconception,
                BoundaryMisconception,
                ScopeMisconception,
            ]
        )
        AllDisjoint(
            [ConceptualHintStrategy, TraceHintStrategy, WorkedExampleHintStrategy]
        )
        AllDisjoint([CodeTracingItem, BugDiagnosisItem, ConceptCheckItem])
        AllDisjoint([RemedialPathway, StandardPathway, AcceleratedPathway])

        # Existential & cardinality constraints
        AssessmentItem.is_a.append(coversTopic.exactly(1, ProgrammingTopic))
        AssessmentItem.is_a.append(hasDifficulty.exactly(1, DifficultyLevel))
        AssessmentItem.is_a.append(diagnosesMisconception.some(Misconception))
        Misconception.is_a.append(hasRecommendedHint.some(HintStrategy))
        Misconception.is_a.append(isMisconceptionOfTopic.exactly(1, ProgrammingTopic))
        ProgrammingTopic.is_a.append(targetsConstruct.some(ProgrammingConstruct))
        ProgrammingTopic.is_a.append(hasDifficulty.exactly(1, DifficultyLevel))

        # Defined classes for automatic HermiT reasoner classification
        class FoundationalTopic(ProgrammingTopic):
            """Inferred class: any ProgrammingTopic at BeginnerLevel."""
            equivalent_to = [ProgrammingTopic & hasDifficulty.some(BeginnerLevel)]

        class AdvancedDiagnosticItem(AssessmentItem):
            """Inferred class: any AssessmentItem at AdvancedLevel."""
            equivalent_to = [AssessmentItem & hasDifficulty.some(AdvancedLevel)]

        # ------------------------------------------------------------------
        # 5. Individuals: Difficulty Levels & Pathways
        # ------------------------------------------------------------------
        lvl_beginner = BeginnerLevel("Beginner")
        lvl_beginner.hasTitle = "Beginner"
        lvl_beginner.hasDescription = "Foundational syntax and linear control flow."

        lvl_intermediate = IntermediateLevel("Intermediate")
        lvl_intermediate.hasTitle = "Intermediate"
        lvl_intermediate.hasDescription = "Multi-branch conditions, loops, and functions."

        lvl_advanced = AdvancedLevel("Advanced")
        lvl_advanced.hasTitle = "Advanced"
        lvl_advanced.hasDescription = "Variable scope, mutable defaults, and recursion."

        pw_remedial = RemedialPathway("RemedialPathwayInst")
        pw_remedial.hasTitle = "Remedial Scaffolding Pathway"
        pw_remedial.hasDescription = "Revisiting prerequisite topics after recurring misconceptions."

        pw_standard = StandardPathway("StandardPathwayInst")
        pw_standard.hasTitle = "Standard Mastery Pathway"
        pw_standard.hasDescription = "Guided progression across Python control flow and functions."

        pw_accelerated = AcceleratedPathway("AcceleratedPathwayInst")
        pw_accelerated.hasTitle = "Accelerated Challenge Pathway"
        pw_accelerated.hasDescription = "Fast progression to advanced scope and recursion tasks."

        # ------------------------------------------------------------------
        # 6. Individuals: Programming Constructs
        # ------------------------------------------------------------------
        c_if_elif = BranchingConstruct("Construct_IfElifElse")
        c_if_elif.hasTitle = "if / elif / else Statement"
        c_if_elif.hasSyntaxTemplate = "if cond:\n    ...\nelif other_cond:\n    ...\nelse:\n    ..."

        c_bool = BranchingConstruct("Construct_BooleanOperators")
        c_bool.hasTitle = "Boolean & Comparison Operators"
        c_bool.hasSyntaxTemplate = "==, !=, <, <=, >, >=, and, or, not"

        c_for_range = IterationConstruct("Construct_ForRange")
        c_for_range.hasTitle = "for Loop with range()"
        c_for_range.hasSyntaxTemplate = "for i in range(start, stop, step):\n    ..."

        c_while = IterationConstruct("Construct_WhileLoop")
        c_while.hasTitle = "while Loop & break/continue"
        c_while.hasSyntaxTemplate = "while condition:\n    if stop_cond:\n        break"

        c_def_return = FunctionConstruct("Construct_DefReturn")
        c_def_return.hasTitle = "def & return Statement"
        c_def_return.hasSyntaxTemplate = "def func(param):\n    return value"

        c_scope_rec = FunctionConstruct("Construct_ScopeRecursion")
        c_scope_rec.hasTitle = "Lexical Scope & Recursive Base Case"
        c_scope_rec.hasSyntaxTemplate = "def rec(n):\n    if n <= 0:\n        return 0\n    return n + rec(n - 1)"

        # ------------------------------------------------------------------
        # 7. Individuals: Hint Strategies
        # ------------------------------------------------------------------
        hs_conceptual = ConceptualHintStrategy("Strategy_Conceptual")
        hs_conceptual.hasTitle = "Conceptual Rule Clarification"
        hs_conceptual.hasDescription = "Prompts learner to recall the underlying Python execution rule."

        hs_trace = TraceHintStrategy("Strategy_ExecutionTrace")
        hs_trace.hasTitle = "Step-by-Step State Trace"
        hs_trace.hasDescription = "Walks through variable values and branch evaluations line-by-line."

        hs_worked = WorkedExampleHintStrategy("Strategy_WorkedExample")
        hs_worked.hasTitle = "Analogous Worked Mini-Example"
        hs_worked.hasDescription = "Shows a concise parallel snippet contrasting common pitfalls."

        # ------------------------------------------------------------------
        # 8. Individuals: 6 Curriculum Topics (Prerequisite DAG)
        # ------------------------------------------------------------------
        t1 = ConditionalTopic("Topic_ConditionalBasics")
        t1.hasTitle = "1. Conditional Basics (if / elif / else)"
        t1.hasDescription = "Evaluating boolean expressions, comparison operators, and mutually exclusive elif chains."
        t1.hasConceptSummary = (
            "In Python, an if/elif/else chain evaluates conditions top-to-bottom and executes ONLY the "
            "first branch whose condition evaluates to True. Equality uses '==' while '=' performs assignment."
        )
        t1.hasDifficulty = lvl_beginner
        t1.hasOrderIndex = 1
        t1.hasMasteryThreshold = 0.70
        t1.targetsConstruct = [c_if_elif, c_bool]

        t2 = ConditionalTopic("Topic_NestedConditionals")
        t2.hasTitle = "2. Nested Conditionals & Boolean Precedence"
        t2.hasDescription = "Combining 'and', 'or', 'not' with operator precedence and nested indentation blocks."
        t2.hasConceptSummary = (
            "Boolean precedence in Python follows: not > and > or. Nested 'if' statements only execute if "
            "the enclosing outer 'if' condition was True. Parentheses clarify compound logic."
        )
        t2.hasDifficulty = lvl_intermediate
        t2.hasOrderIndex = 2
        t2.hasMasteryThreshold = 0.70
        t2.hasPrerequisite = [t1]
        t2.targetsConstruct = [c_if_elif, c_bool]

        t3 = LoopTopic("Topic_ForLoops")
        t3.hasTitle = "3. For Loops & range() Boundaries"
        t3.hasDescription = "Definite iteration over sequences and half-open intervals in range(start, stop, step)."
        t3.hasConceptSummary = (
            "Python's range(start, stop) generates integers from 'start' up to 'stop - 1' (stop is exclusive). "
            "Accumulators should be initialised outside the loop before iterating."
        )
        t3.hasDifficulty = lvl_beginner
        t3.hasOrderIndex = 3
        t3.hasMasteryThreshold = 0.70
        t3.hasPrerequisite = [t1]
        t3.targetsConstruct = [c_for_range]

        t4 = LoopTopic("Topic_WhileLoopsControl")
        t4.hasTitle = "4. While Loops, break & continue"
        t4.hasDescription = "Indefinite iteration, loop state updates, and control transfer with break and continue."
        t4.hasConceptSummary = (
            "A while loop repeats while its condition stays True; the loop variable must change toward termination "
            "to avoid infinite loops. 'break' exits the loop immediately, whereas 'continue' skips to the next iteration."
        )
        t4.hasDifficulty = lvl_intermediate
        t4.hasOrderIndex = 4
        t4.hasMasteryThreshold = 0.75
        t4.hasPrerequisite = [t3]
        t4.targetsConstruct = [c_while]

        t5 = FunctionTopic("Topic_FunctionDefinitions")
        t5.hasTitle = "5. Function Definitions, Parameters & return"
        t5.hasDescription = "Defining reusable functions, passing arguments, and distinguishing return from print()."
        t5.hasConceptSummary = (
            "The 'return' statement sends a value back to the caller and exits the function immediately. "
            "Calling print() displays text to stdout but leaves the function returning None unless return is used."
        )
        t5.hasDifficulty = lvl_intermediate
        t5.hasOrderIndex = 5
        t5.hasMasteryThreshold = 0.75
        t5.hasPrerequisite = [t3]
        t5.targetsConstruct = [c_def_return]

        t6 = FunctionTopic("Topic_ScopeAndRecursion")
        t6.hasTitle = "6. Variable Scope & Introductory Recursion"
        t6.hasDescription = "LEGB variable scope, mutable default argument pitfalls, and recursive base cases."
        t6.hasConceptSummary = (
            "Variables assigned inside a function are local unless declared global, and cannot be read before local "
            "assignment. Mutable default arguments (like list=[]) are evaluated once at function definition time. "
            "Every recursive function requires a reachable base case."
        )
        t6.hasDifficulty = lvl_advanced
        t6.hasOrderIndex = 6
        t6.hasMasteryThreshold = 0.80
        t6.hasPrerequisite = [t4, t5]
        t6.targetsConstruct = [c_scope_rec, c_def_return]

        # ------------------------------------------------------------------
        # 9. Individuals: 12 Documented Misconceptions with 3-Tier Hints
        # ------------------------------------------------------------------
        m1 = LogicMisconception("Misconception_ElifFallthrough")
        m1.hasTitle = "Sequential Elif Fallthrough Assumption"
        m1.hasDescription = "Learner assumes multiple true elif branches execute like independent if statements."
        m1.hasMisconceptionPattern = "Treats if/elif/else as sequential independent if blocks."
        m1.isMisconceptionOfTopic = t1
        m1.hasRecommendedHint = [hs_conceptual, hs_trace]
        m1.requiresRemediationTopic = [t1]
        m1.hasHintStep1 = "Remember that an if/elif/else block is mutually exclusive: once ONE condition matches, the rest of the chain is skipped."
        m1.hasHintStep2 = "Trace from top to bottom: check the very first 'if' condition. If it is True, mark that branch and jump past the entire elif/else block."
        m1.hasHintStep3 = "Example: for x = 15, 'if x > 5: print(\"A\")' followed by 'elif x > 10: print(\"B\")' prints ONLY 'A', because the first condition succeeded."
        m1.hasReasoningRule = "Selected output included statements from later elif/else branches after an earlier branch already evaluated to True."

        m2 = SyntaxMisconception("Misconception_AssignmentVsEquality")
        m2.hasTitle = "Assignment (=) vs Equality (==) Confusion"
        m2.hasDescription = "Learner confuses variable assignment '=' with equality comparison '==' or ignores operator syntax."
        m2.hasMisconceptionPattern = "Uses '=' inside conditional test or misreads '==' result."
        m2.isMisconceptionOfTopic = t1
        m2.hasRecommendedHint = [hs_conceptual, hs_worked]
        m2.requiresRemediationTopic = [t1]
        m2.hasHintStep1 = "In Python, '=' assigns a value to a variable, whereas '==' compares two values and returns a boolean (True or False)."
        m2.hasHintStep2 = "Inspect the conditional header carefully: using a single '=' inside 'if x = 5:' triggers a SyntaxError in Python."
        m2.hasHintStep3 = "Correct pattern: 'if score == 100:' checks equality; 'score = 100' stores 100 in score."
        m2.hasReasoningRule = "Learner overlooked single '=' inside an 'if' header or confused assignment side effects with boolean equality."

        m3 = LogicMisconception("Misconception_BooleanPrecedence")
        m3.hasTitle = "Left-to-Right Boolean Evaluation Neglecting Precedence"
        m3.hasDescription = "Learner evaluates 'or' before 'and' strictly left-to-right instead of applying not > and > or."
        m3.hasMisconceptionPattern = "Evaluates (A or B) and C when expression is A or B and C."
        m3.isMisconceptionOfTopic = t2
        m3.hasRecommendedHint = [hs_conceptual, hs_trace]
        m3.requiresRemediationTopic = [t1, t2]
        m3.hasHintStep1 = "Python boolean operators do NOT have equal precedence: 'not' binds tightest, then 'and', and finally 'or'."
        m3.hasHintStep2 = "Group the 'and' sub-expression with mental parentheses first, then combine the result with 'or'."
        m3.hasHintStep3 = "Example: True or False and False evaluates as True or (False and False) -> True or False -> True."
        m3.hasReasoningRule = "Answer matches strict left-to-right evaluation rather than Python's precedence hierarchy (not > and > or)."

        m4 = LogicMisconception("Misconception_OuterIfBypass")
        m4.hasTitle = "Nested Inner Branch Execution When Outer Fails"
        m4.hasDescription = "Learner assumes an inner nested 'if' or its 'else' executes even when the outer 'if' condition is False."
        m4.hasMisconceptionPattern = "Evaluates nested indentation block independently of outer guard."
        m4.isMisconceptionOfTopic = t2
        m4.hasRecommendedHint = [hs_trace, hs_worked]
        m4.requiresRemediationTopic = [t1]
        m4.hasHintStep1 = "Check indentation! A nested 'if/else' belongs completely inside the outer 'if' body."
        m4.hasHintStep2 = "If the outer 'if' condition is False, Python skips the entire indented block inside it, including the inner 'else'."
        m4.hasHintStep3 = "Trace rule: match every 'else' with the 'if' at the exact same indentation column."
        m4.hasReasoningRule = "Chosen output could only occur if Python entered a nested block whose outer guard was False."

        m5 = BoundaryMisconception("Misconception_RangeInclusiveStop")
        m5.hasTitle = "Inclusive Upper Bound in range()"
        m5.hasDescription = "Learner assumes range(start, stop) includes the stop value."
        m5.hasMisconceptionPattern = "Treats range(1, 5) as [1, 2, 3, 4, 5]."
        m5.isMisconceptionOfTopic = t3
        m5.hasRecommendedHint = [hs_conceptual, hs_trace]
        m5.requiresRemediationTopic = [t3]
        m5.hasHintStep1 = "Python's range(start, stop) is half-open: it includes 'start' and stops BEFORE 'stop'."
        m5.hasHintStep2 = "List the sequence starting at start and stop at stop - 1 (or count total iterations = stop - start)."
        m5.hasHintStep3 = "Example: list(range(1, 5)) produces [1, 2, 3, 4], which has 4 items, NOT 5."
        m5.hasReasoningRule = "Predicted value or iteration count equals the inclusive interval (included the stop endpoint)."

        m6 = LogicMisconception("Misconception_AccumulatorReset")
        m6.hasTitle = "Accumulator Initialised Inside Loop Body"
        m6.hasDescription = "Learner misses that resetting total = 0 inside a loop overwrites previous iterations."
        m6.hasMisconceptionPattern = "Computes cumulative sum as if initialisation happened before the loop."
        m6.isMisconceptionOfTopic = t3
        m6.hasRecommendedHint = [hs_trace, hs_worked]
        m6.requiresRemediationTopic = [t3]
        m6.hasHintStep1 = "Look closely at which lines are indented inside the 'for' loop body — every indented line runs on EVERY iteration."
        m6.hasHintStep2 = "Trace 'total' on iteration 1, iteration 2, and the final iteration. Does 'total = 0' erase prior additions?"
        m6.hasHintStep3 = "If 'total = 0' is inside the loop, only the final iteration's addition survives. Move initialisation above 'for' to accumulate."
        m6.hasReasoningRule = "Learner computed full cumulative sum even though the accumulator variable was re-initialised inside the loop body."

        m7 = BoundaryMisconception("Misconception_InfiniteWhileNoUpdate")
        m7.hasTitle = "Overlooking Missing Loop State Update"
        m7.hasDescription = "Learner assumes a while loop terminates automatically without updating its control variable."
        m7.hasMisconceptionPattern = "Assumes termination when loop condition variable never changes."
        m7.isMisconceptionOfTopic = t4
        m7.hasRecommendedHint = [hs_conceptual, hs_trace]
        m7.requiresRemediationTopic = [t4]
        m7.hasHintStep1 = "A while loop does not advance a counter automatically — check whether the condition variable changes inside the loop."
        m7.hasHintStep2 = "Trace the loop variable after pass 1 and pass 2. If it remains identical, will the condition ever become False?"
        m7.hasHintStep3 = "Example: 'while n > 0: print(n)' without 'n -= 1' loops forever (infinite loop)."
        m7.hasReasoningRule = "Learner predicted finite output for a while loop whose condition variable is invariant or moves away from termination."

        m8 = LogicMisconception("Misconception_BreakVsContinue")
        m8.hasTitle = "Confusing break and continue Control Flow"
        m8.hasDescription = "Learner confuses skipping the current iteration (continue) with exiting the entire loop (break)."
        m8.hasMisconceptionPattern = "Treats continue as break or assumes break still executes remaining iterations."
        m8.isMisconceptionOfTopic = t4
        m8.hasRecommendedHint = [hs_conceptual, hs_worked]
        m8.requiresRemediationTopic = [t3, t4]
        m8.hasHintStep1 = "'break' terminates the entire loop immediately; 'continue' skips ONLY the rest of the current iteration and jumps back to the loop header."
        m8.hasHintStep2 = "Trace when the condition triggers: does execution jump to the next item in the loop, or straight outside the loop?"
        m8.hasHintStep3 = "With 'if i == 2: continue', iteration 2's trailing print is skipped, but iteration 3 still runs."
        m8.hasReasoningRule = "Output reflects stopping all future iterations on 'continue' or continuing iterations after 'break'."

        m9 = ScopeMisconception("Misconception_ReturnVsPrint")
        m9.hasTitle = "Confusing print() Output with Function return Value"
        m9.hasDescription = "Learner assumes a function that prints a value also returns that value to the caller."
        m9.hasMisconceptionPattern = "Expects print(x) inside def to substitute for return x."
        m9.isMisconceptionOfTopic = t5
        m9.hasRecommendedHint = [hs_conceptual, hs_worked]
        m9.requiresRemediationTopic = [t5]
        m9.hasHintStep1 = "Distinguish screen output from data flow: print() writes text to the console, whereas 'return' hands a value back to the caller."
        m9.hasHintStep2 = "If a function finishes without executing a 'return' statement, Python implicitly returns None."
        m9.hasHintStep3 = "Example: def f(): print(5) -> res = f() prints 5, then res holds None (so res + 1 raises TypeError)."
        m9.hasReasoningRule = "Learner treated printed console text as the returned expression value instead of None."

        m10 = LogicMisconception("Misconception_EarlyReturnUnreachable")
        m10.hasTitle = "Assuming Code After return Still Executes"
        m10.hasDescription = "Learner expects statements following an executed return statement inside a function to run."
        m10.hasMisconceptionPattern = "Traces lines sequentially past an unconditional return."
        m10.isMisconceptionOfTopic = t5
        m10.hasRecommendedHint = [hs_trace, hs_conceptual]
        m10.requiresRemediationTopic = [t5]
        m10.hasHintStep1 = "Executing 'return' exits the function immediately and hands control back to the calling line."
        m10.hasHintStep2 = "As soon as your trace hits a 'return' statement, stop tracing inside that function — any lines below it are unreachable."
        m10.hasHintStep3 = "Example: in 'return a; return b', only 'a' is ever returned."
        m10.hasReasoningRule = "Selected result incorporates computations or a second return occurring after an already-executed return."

        m11 = ScopeMisconception("Misconception_LocalScopeLeak")
        m11.hasTitle = "Local Scope / UnboundLocalError Misconception"
        m11.hasDescription = "Learner assumes local function variables leak globally or modifies a global variable without 'global'."
        m11.hasMisconceptionPattern = "Expects local assignment inside def to mutate outer variable or ignore UnboundLocalError."
        m11.isMisconceptionOfTopic = t6
        m11.hasRecommendedHint = [hs_conceptual, hs_trace]
        m11.requiresRemediationTopic = [t5, t6]
        m11.hasHintStep1 = "Assigning to a variable anywhere inside a function marks that variable name as LOCAL to the function."
        m11.hasHintStep2 = "Check whether the inner function assigns 'x = ...' — if it reads 'x' before assigning locally without 'global x', Python raises UnboundLocalError; otherwise outer 'x' stays unchanged."
        m11.hasHintStep3 = "In 'x = 10; def f(): x = 20; f(); print(x)', the outer x remains 10 because f created a separate local x."
        m11.hasReasoningRule = "Learner assumed inner assignment mutated global state or overlooked Python's compile-time local binding rule."

        m12 = BoundaryMisconception("Misconception_MissingBaseCaseOrDefault")
        m12.hasTitle = "Mutable Default Argument & Recursive Base Case Oversight"
        m12.hasDescription = "Learner assumes default list arguments re-create per call or overlooks missing recursion termination."
        m12.hasMisconceptionPattern = "Treats def f(items=[]) as fresh list each call or ignores missing base case."
        m12.isMisconceptionOfTopic = t6
        m12.hasRecommendedHint = [hs_conceptual, hs_worked]
        m12.requiresRemediationTopic = [t5, t6]
        m12.hasHintStep1 = "Check two critical Python rules: (1) default arguments are evaluated ONCE at 'def' time, and (2) recursive functions need a base case that returns without recursing."
        m12.hasHintStep2 = "Trace the second call to the function or trace recursion down toward 0: does the list keep prior elements, or does the call stack ever stop?"
        m12.hasHintStep3 = "Use 'items=None' and 'if items is None: items = []' for fresh lists, and always guard recursion with 'if n <= 0: return ...'."
        m12.hasReasoningRule = "Learner assumed fresh default object per invocation or missed unbounded recursion depth."

        # ------------------------------------------------------------------
        # 10. Individuals: 18 Diagnostic Assessment Items (3 per Topic)
        # ------------------------------------------------------------------
        items_spec = [
            # --- Topic 1: Conditional Basics ---
            {
                "id": "Item_Cond_1",
                "cls": CodeTracingItem,
                "topic": t1,
                "difficulty": lvl_beginner,
                "title": "Elif Chain Output Trace",
                "code": (
                    "score = 85\n"
                    "if score >= 70:\n"
                    "    print('Pass')\n"
                    "elif score >= 80:\n"
                    "    print('Merit')\n"
                    "else:\n"
                    "    print('Retry')"
                ),
                "prompt": "What does this Python snippet print?",
                "expected": "A",
                "explanation": "score is 85, so 'score >= 70' is evaluated first and is True. Python prints 'Pass' and skips the remaining elif/else branches.",
                "misconceptions": [m1, m2],
                "options": [
                    {"id": "A", "text": "Pass", "misconception_id": None},
                    {"id": "B", "text": "Pass followed by Merit", "misconception_id": "Misconception_ElifFallthrough"},
                    {"id": "C", "text": "Merit", "misconception_id": "Misconception_ElifFallthrough"},
                    {"id": "D", "text": "Pass, Merit, and Retry", "misconception_id": "Misconception_ElifFallthrough"},
                ],
            },
            {
                "id": "Item_Cond_2",
                "cls": BugDiagnosisItem,
                "topic": t1,
                "difficulty": lvl_beginner,
                "title": "Diagnose Equality Bug in Condition",
                "code": (
                    "status = 'ready'\n"
                    "if status = 'ready':\n"
                    "    print('Go')"
                ),
                "prompt": "What happens when you run this code?",
                "expected": "B",
                "explanation": "A single '=' is the assignment operator and is invalid syntax inside an 'if' condition; '==' must be used for comparison.",
                "misconceptions": [m2],
                "options": [
                    {"id": "A", "text": "It prints Go", "misconception_id": "Misconception_AssignmentVsEquality"},
                    {"id": "B", "text": "SyntaxError because '=' is assignment, not '=='", "misconception_id": None},
                    {"id": "C", "text": "It prints nothing because status becomes False", "misconception_id": "Misconception_AssignmentVsEquality"},
                    {"id": "D", "text": "NameError on status", "misconception_id": "Misconception_AssignmentVsEquality"},
                ],
            },
            {
                "id": "Item_Cond_3",
                "cls": ConceptCheckItem,
                "topic": t1,
                "difficulty": lvl_beginner,
                "title": "Mutually Exclusive Boundary Check",
                "code": (
                    "temp = 0\n"
                    "if temp > 0:\n"
                    "    label = 'Positive'\n"
                    "elif temp < 0:\n"
                    "    label = 'Negative'\n"
                    "else:\n"
                    "    label = 'Zero'\n"
                    "print(label)"
                ),
                "prompt": "What is printed when temp = 0?",
                "expected": "C",
                "explanation": "Neither 0 > 0 nor 0 < 0 is True, so execution falls into the default 'else' branch and prints 'Zero'.",
                "misconceptions": [m1, m2],
                "options": [
                    {"id": "A", "text": "Positive", "misconception_id": "Misconception_ElifFallthrough"},
                    {"id": "B", "text": "Negative", "misconception_id": "Misconception_AssignmentVsEquality"},
                    {"id": "C", "text": "Zero", "misconception_id": None},
                    {"id": "D", "text": "Positive then Zero", "misconception_id": "Misconception_ElifFallthrough"},
                ],
            },
            # --- Topic 2: Nested Conditionals & Boolean Precedence ---
            {
                "id": "Item_Nested_1",
                "cls": CodeTracingItem,
                "topic": t2,
                "difficulty": lvl_intermediate,
                "title": "Boolean Precedence Evaluation",
                "code": (
                    "is_admin = True\n"
                    "has_key = False\n"
                    "is_active = False\n"
                    "if is_admin or has_key and is_active:\n"
                    "    print('Access Granted')\n"
                    "else:\n"
                    "    print('Denied')"
                ),
                "prompt": "Which output is produced by Python's operator precedence?",
                "expected": "A",
                "explanation": "'and' has higher precedence than 'or', so it evaluates as True or (False and False) -> True or False -> True, printing 'Access Granted'.",
                "misconceptions": [m3],
                "options": [
                    {"id": "A", "text": "Access Granted", "misconception_id": None},
                    {"id": "B", "text": "Denied (because left-to-right gives True and False = False)", "misconception_id": "Misconception_BooleanPrecedence"},
                    {"id": "C", "text": "SyntaxError due to missing parentheses", "misconception_id": "Misconception_BooleanPrecedence"},
                    {"id": "D", "text": "Both Access Granted and Denied", "misconception_id": "Misconception_ElifFallthrough"},
                ],
            },
            {
                "id": "Item_Nested_2",
                "cls": CodeTracingItem,
                "topic": t2,
                "difficulty": lvl_intermediate,
                "title": "Nested Indentation Guard Trace",
                "code": (
                    "age = 16\n"
                    "has_id = True\n"
                    "if age >= 18:\n"
                    "    if has_id:\n"
                    "        print('Enter')\n"
                    "    else:\n"
                    "        print('Need ID')\n"
                    "print('Done')"
                ),
                "prompt": "What is printed for age = 16 and has_id = True?",
                "expected": "C",
                "explanation": "Outer 'if age >= 18' is False, so the entire nested if/else block is skipped. Only the unindented 'print(\"Done\")' executes.",
                "misconceptions": [m4],
                "options": [
                    {"id": "A", "text": "Need ID followed by Done", "misconception_id": "Misconception_OuterIfBypass"},
                    {"id": "B", "text": "Enter followed by Done", "misconception_id": "Misconception_OuterIfBypass"},
                    {"id": "C", "text": "Done", "misconception_id": None},
                    {"id": "D", "text": "Nothing is printed", "misconception_id": "Misconception_OuterIfBypass"},
                ],
            },
            {
                "id": "Item_Nested_3",
                "cls": ConceptCheckItem,
                "topic": t2,
                "difficulty": lvl_intermediate,
                "title": "Negation Precedence with not",
                "code": (
                    "x = 5\n"
                    "y = 10\n"
                    "print(not x > 10 and y == 10)"
                ),
                "prompt": "What boolean value is printed?",
                "expected": "B",
                "explanation": "Comparison runs first (x > 10 is False), then 'not False' is True, and 'True and (y == 10)' evaluates to True.",
                "misconceptions": [m3, m4],
                "options": [
                    {"id": "A", "text": "False", "misconception_id": "Misconception_BooleanPrecedence"},
                    {"id": "B", "text": "True", "misconception_id": None},
                    {"id": "C", "text": "TypeError", "misconception_id": "Misconception_BooleanPrecedence"},
                    {"id": "D", "text": "None", "misconception_id": "Misconception_OuterIfBypass"},
                ],
            },
            # --- Topic 3: For Loops & range() ---
            {
                "id": "Item_For_1",
                "cls": CodeTracingItem,
                "topic": t3,
                "difficulty": lvl_beginner,
                "title": "Half-Open range() Sequence",
                "code": (
                    "nums = []\n"
                    "for i in range(1, 5):\n"
                    "    nums.append(i)\n"
                    "print(nums)"
                ),
                "prompt": "What list is printed?",
                "expected": "B",
                "explanation": "range(1, 5) starts at 1 and stops before 5, yielding [1, 2, 3, 4].",
                "misconceptions": [m5],
                "options": [
                    {"id": "A", "text": "[1, 2, 3, 4, 5]", "misconception_id": "Misconception_RangeInclusiveStop"},
                    {"id": "B", "text": "[1, 2, 3, 4]", "misconception_id": None},
                    {"id": "C", "text": "[0, 1, 2, 3, 4]", "misconception_id": "Misconception_RangeInclusiveStop"},
                    {"id": "D", "text": "[2, 3, 4, 5]", "misconception_id": "Misconception_RangeInclusiveStop"},
                ],
            },
            {
                "id": "Item_For_2",
                "cls": BugDiagnosisItem,
                "topic": t3,
                "difficulty": lvl_beginner,
                "title": "Accumulator Reset Inside Loop",
                "code": (
                    "for n in [2, 4, 6]:\n"
                    "    total = 0\n"
                    "    total += n\n"
                    "print(total)"
                ),
                "prompt": "What value is printed after the loop finishes?",
                "expected": "C",
                "explanation": "'total = 0' is indented inside the loop, so total resets to 0 on every iteration. On the final pass (n = 6), total becomes 6.",
                "misconceptions": [m6],
                "options": [
                    {"id": "A", "text": "12", "misconception_id": "Misconception_AccumulatorReset"},
                    {"id": "B", "text": "0", "misconception_id": "Misconception_AccumulatorReset"},
                    {"id": "C", "text": "6", "misconception_id": None},
                    {"id": "D", "text": "2", "misconception_id": "Misconception_AccumulatorReset"},
                ],
            },
            {
                "id": "Item_For_3",
                "cls": CodeTracingItem,
                "topic": t3,
                "difficulty": lvl_beginner,
                "title": "Stepped range() Iteration Count",
                "code": (
                    "count = 0\n"
                    "for i in range(0, 10, 3):\n"
                    "    count += 1\n"
                    "print(count)"
                ),
                "prompt": "How many iterations does this loop execute?",
                "expected": "A",
                "explanation": "range(0, 10, 3) generates 0, 3, 6, 9 — a total of 4 values.",
                "misconceptions": [m5, m6],
                "options": [
                    {"id": "A", "text": "4", "misconception_id": None},
                    {"id": "B", "text": "3", "misconception_id": "Misconception_RangeInclusiveStop"},
                    {"id": "C", "text": "5", "misconception_id": "Misconception_RangeInclusiveStop"},
                    {"id": "D", "text": "10", "misconception_id": "Misconception_AccumulatorReset"},
                ],
            },
            # --- Topic 4: While Loops, break & continue ---
            {
                "id": "Item_While_1",
                "cls": BugDiagnosisItem,
                "topic": t4,
                "difficulty": lvl_intermediate,
                "title": "Missing While Loop State Update",
                "code": (
                    "count = 3\n"
                    "while count > 0:\n"
                    "    print(count)\n"
                    "    count += 1"
                ),
                "prompt": "What behaviour does this loop exhibit?",
                "expected": "D",
                "explanation": "count starts at 3 and increases (+= 1), so 'count > 0' remains True indefinitely, causing an infinite loop.",
                "misconceptions": [m7],
                "options": [
                    {"id": "A", "text": "Prints 3, 2, 1 and stops", "misconception_id": "Misconception_InfiniteWhileNoUpdate"},
                    {"id": "B", "text": "Prints 3 once and exits", "misconception_id": "Misconception_InfiniteWhileNoUpdate"},
                    {"id": "C", "text": "Prints nothing", "misconception_id": "Misconception_InfiniteWhileNoUpdate"},
                    {"id": "D", "text": "Runs indefinitely (infinite loop)", "misconception_id": None},
                ],
            },
            {
                "id": "Item_While_2",
                "cls": CodeTracingItem,
                "topic": t4,
                "difficulty": lvl_intermediate,
                "title": "Tracing continue in a Loop",
                "code": (
                    "out = []\n"
                    "i = 0\n"
                    "while i < 4:\n"
                    "    i += 1\n"
                    "    if i == 2:\n"
                    "        continue\n"
                    "    out.append(i)\n"
                    "print(out)"
                ),
                "prompt": "What list is printed?",
                "expected": "B",
                "explanation": "'continue' skips out.append(i) only when i == 2, then resumes the while loop for i = 3 and i = 4, producing [1, 3, 4].",
                "misconceptions": [m8],
                "options": [
                    {"id": "A", "text": "[1]", "misconception_id": "Misconception_BreakVsContinue"},
                    {"id": "B", "text": "[1, 3, 4]", "misconception_id": None},
                    {"id": "C", "text": "[1, 2, 3, 4]", "misconception_id": "Misconception_BreakVsContinue"},
                    {"id": "D", "text": "[1, 2]", "misconception_id": "Misconception_BreakVsContinue"},
                ],
            },
            {
                "id": "Item_While_3",
                "cls": CodeTracingItem,
                "topic": t4,
                "difficulty": lvl_intermediate,
                "title": "Tracing break Termination",
                "code": (
                    "out = []\n"
                    "for x in [10, 20, 30, 40]:\n"
                    "    if x == 30:\n"
                    "        break\n"
                    "    out.append(x)\n"
                    "print(out)"
                ),
                "prompt": "What is printed?",
                "expected": "A",
                "explanation": "10 and 20 are appended; when x == 30, 'break' immediately exits the loop before appending 30 or visiting 40.",
                "misconceptions": [m8, m7],
                "options": [
                    {"id": "A", "text": "[10, 20]", "misconception_id": None},
                    {"id": "B", "text": "[10, 20, 40]", "misconception_id": "Misconception_BreakVsContinue"},
                    {"id": "C", "text": "[10, 20, 30]", "misconception_id": "Misconception_BreakVsContinue"},
                    {"id": "D", "text": "[10, 20, 30, 40]", "misconception_id": "Misconception_InfiniteWhileNoUpdate"},
                ],
            },
            # --- Topic 5: Function Definitions & return ---
            {
                "id": "Item_Func_1",
                "cls": BugDiagnosisItem,
                "topic": t5,
                "difficulty": lvl_intermediate,
                "title": "print() Instead of return Value",
                "code": (
                    "def double(n):\n"
                    "    print(n * 2)\n\n"
                    "result = double(5)\n"
                    "print('Result:', result)"
                ),
                "prompt": "What are the two lines printed?",
                "expected": "C",
                "explanation": "double(5) prints 10 inside the function, but lacks a 'return' statement so it returns None. Thus 'Result: None' is printed second.",
                "misconceptions": [m9],
                "options": [
                    {"id": "A", "text": "10 then Result: 10", "misconception_id": "Misconception_ReturnVsPrint"},
                    {"id": "B", "text": "Only Result: 10", "misconception_id": "Misconception_ReturnVsPrint"},
                    {"id": "C", "text": "10 then Result: None", "misconception_id": None},
                    {"id": "D", "text": "TypeError on assignment", "misconception_id": "Misconception_ReturnVsPrint"},
                ],
            },
            {
                "id": "Item_Func_2",
                "cls": CodeTracingItem,
                "topic": t5,
                "difficulty": lvl_intermediate,
                "title": "Early return Exits Function",
                "code": (
                    "def check(n):\n"
                    "    if n > 0:\n"
                    "        return 'Positive'\n"
                    "    return 'Non-positive'\n"
                    "    print('Finished')\n\n"
                    "print(check(4))"
                ),
                "prompt": "What is printed when check(4) is called?",
                "expected": "A",
                "explanation": "When n = 4, 'return \"Positive\"' executes immediately, exiting check(). Neither the second return nor print('Finished') runs.",
                "misconceptions": [m10],
                "options": [
                    {"id": "A", "text": "Positive", "misconception_id": None},
                    {"id": "B", "text": "Positive then Finished", "misconception_id": "Misconception_EarlyReturnUnreachable"},
                    {"id": "C", "text": "Non-positive", "misconception_id": "Misconception_EarlyReturnUnreachable"},
                    {"id": "D", "text": "Finished then Positive", "misconception_id": "Misconception_EarlyReturnUnreachable"},
                ],
            },
            {
                "id": "Item_Func_3",
                "cls": ConceptCheckItem,
                "topic": t5,
                "difficulty": lvl_intermediate,
                "title": "Combining Returned Function Values",
                "code": (
                    "def add(a, b=3):\n"
                    "    return a + b\n\n"
                    "print(add(4) + add(2, 5))"
                ),
                "prompt": "What integer does this expression print?",
                "expected": "B",
                "explanation": "add(4) uses default b=3 to return 7; add(2, 5) overrides b=5 to return 7. 7 + 7 = 14.",
                "misconceptions": [m9, m10],
                "options": [
                    {"id": "A", "text": "None", "misconception_id": "Misconception_ReturnVsPrint"},
                    {"id": "B", "text": "14", "misconception_id": None},
                    {"id": "C", "text": "12", "misconception_id": "Misconception_EarlyReturnUnreachable"},
                    {"id": "D", "text": "9", "misconception_id": "Misconception_EarlyReturnUnreachable"},
                ],
            },
            # --- Topic 6: Variable Scope & Recursion ---
            {
                "id": "Item_Scope_1",
                "cls": BugDiagnosisItem,
                "topic": t6,
                "difficulty": lvl_advanced,
                "title": "Local vs Global Variable Binding",
                "code": (
                    "x = 10\n"
                    "def update():\n"
                    "    x = 25\n"
                    "    return x\n\n"
                    "update()\n"
                    "print(x)"
                ),
                "prompt": "What value of x is printed at the module level?",
                "expected": "A",
                "explanation": "Assigning 'x = 25' inside update() creates a local variable x without modifying the global x (which remains 10).",
                "misconceptions": [m11],
                "options": [
                    {"id": "A", "text": "10", "misconception_id": None},
                    {"id": "B", "text": "25", "misconception_id": "Misconception_LocalScopeLeak"},
                    {"id": "C", "text": "UnboundLocalError", "misconception_id": "Misconception_LocalScopeLeak"},
                    {"id": "D", "text": "None", "misconception_id": "Misconception_ReturnVsPrint"},
                ],
            },
            {
                "id": "Item_Scope_2",
                "cls": BugDiagnosisItem,
                "topic": t6,
                "difficulty": lvl_advanced,
                "title": "Mutable Default Argument Persistence",
                "code": (
                    "def add_item(val, bucket=[]):\n"
                    "    bucket.append(val)\n"
                    "    return bucket\n\n"
                    "print(add_item(1))\n"
                    "print(add_item(2))"
                ),
                "prompt": "What does the SECOND print(add_item(2)) output?",
                "expected": "C",
                "explanation": "Default mutable list 'bucket=[]' is created once at def time and shared across calls, so the second call appends 2 to [1], yielding [1, 2].",
                "misconceptions": [m12],
                "options": [
                    {"id": "A", "text": "[2]", "misconception_id": "Misconception_MissingBaseCaseOrDefault"},
                    {"id": "B", "text": "[1]", "misconception_id": "Misconception_MissingBaseCaseOrDefault"},
                    {"id": "C", "text": "[1, 2]", "misconception_id": None},
                    {"id": "D", "text": "NameError", "misconception_id": "Misconception_LocalScopeLeak"},
                ],
            },
            {
                "id": "Item_Scope_3",
                "cls": CodeTracingItem,
                "topic": t6,
                "difficulty": lvl_advanced,
                "title": "Recursive Function Base Case Trace",
                "code": (
                    "def sum_down(n):\n"
                    "    if n <= 1:\n"
                    "        return 1\n"
                    "    return n + sum_down(n - 1)\n\n"
                    "print(sum_down(4))"
                ),
                "prompt": "What value does sum_down(4) return and print?",
                "expected": "B",
                "explanation": "sum_down(4) = 4 + sum_down(3) = 4 + 3 + sum_down(2) = 4 + 3 + 2 + 1 = 10.",
                "misconceptions": [m12, m10],
                "options": [
                    {"id": "A", "text": "9", "misconception_id": "Misconception_MissingBaseCaseOrDefault"},
                    {"id": "B", "text": "10", "misconception_id": None},
                    {"id": "C", "text": "RecursionError (infinite recursion)", "misconception_id": "Misconception_MissingBaseCaseOrDefault"},
                    {"id": "D", "text": "4", "misconception_id": "Misconception_EarlyReturnUnreachable"},
                ],
            },
        ]

        misconception_map = {m.name: m for m in onto.Misconception.instances()}

        for spec in items_spec:
            item = spec["cls"](spec["id"])
            item.coversTopic = spec["topic"]
            item.hasDifficulty = spec["difficulty"]
            item.hasTitle = spec["title"]
            item.hasCodeSnippet = spec["code"]
            item.hasPromptText = spec["prompt"]
            item.hasExpectedAnswer = spec["expected"]
            item.hasCorrectExplanation = spec["explanation"]
            item.diagnosesMisconception = spec["misconceptions"]
            # Store structured options JSON with OWL misconception IRI links
            enriched_options = []
            for opt in spec["options"]:
                misc_iri = None
                if opt["misconception_id"]:
                    misc_iri = misconception_map[opt["misconception_id"]].iri
                enriched_options.append(
                    {
                        "id": opt["id"],
                        "text": opt["text"],
                        "misconception_id": opt["misconception_id"],
                        "misconception_iri": misc_iri,
                    }
                )
            item.hasOptionsJson = json.dumps(enriched_options)

        # Save initial OWL file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        onto.save(file=str(output_path), format="rdfxml")

        # Run HermiT DL reasoner to validate consistency and infer defined classes
        sync_reasoner_hermit(infer_property_values=True)
        onto.save(file=str(output_path), format="rdfxml")

    return output_path


if __name__ == "__main__":
    out = create_ontology()
    print(f"Ontology created and HermiT-verified at: {out}")
