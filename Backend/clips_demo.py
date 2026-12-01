import clips


# Create the Expert System environment
env = clips.Environment()


# ==========================================
# KNOWLEDGE BASE
# ==========================================

# Rule 01: Environmental analysis

env.build("""
(defrule R009

    (declare (salience 90))

    (lighting low)

    =>

    (assert (vision-risk high))

    (assert (rule-fired R009))
)
""")


# Rule 02: Sensor suitability

env.build("""
(defrule R019

    (declare (salience 70))

    (mapping 2d)

    =>

    (assert (candidate-sensor lidar))

    (assert (rule-fired R019))
)
""")


# Rule 03: Recommendation

env.build("""
(defrule R030

    (declare (salience 60))

    (vision-risk high)

    (candidate-sensor lidar)

    =>

    (assert (recommendation lidar))

    (assert (rule-fired R030))
)
""")


# ==========================================
# WORKING MEMORY
# ==========================================

env.reset()

env.assert_string("(lighting low)")
env.assert_string("(mapping 2d)")


# Display initial facts

print("\nINITIAL FACTS")

for fact in env.facts():
    print(fact)


# ==========================================
# INFERENCE ENGINE
# ==========================================

print("\nINFERENCE PROCESS")

step = 1

while True:

    activations = list(env.activations())

    if not activations:
        break

    print(f"\nStep {step}")

    print("Conflict set:")

    for activation in activations:
        print(activation)

    print("Selected activation:")
    print(activations[0])

    env.run(1)

    step += 1


# ==========================================
# RESULTS
# ==========================================

print("\nFINAL WORKING MEMORY")

for fact in env.facts():
    print(fact)


print("\nRECOMMENDATIONS")

for fact in env.facts():

    if fact.template.name == "recommendation":
        print(fact)


print("\nRULES FIRED")

for fact in env.facts():

    if fact.template.name == "rule-fired":
        print(fact)