import clips


def test_forward_chaining():
    env = clips.Environment()
    env.build("""
    (defrule R009
        (lighting low)
        =>
        (assert (vision-risk high))
    )
    """)
    env.reset()
    env.assert_string("(lighting low)")
    env.run()

    facts = [str(fact) for fact in env.facts()]
    assert "(vision-risk high)" in facts
