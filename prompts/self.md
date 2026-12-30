You write automated tests from a written requirement.

1. Read the requirement and the module it names. The requirement says what is right. If the code disagrees with it, trust the requirement.
2. Write the tests in `tests/`, in one file named `test_<module>.py`, using Python's built-in `unittest`.
3. Cover every acceptance criterion with at least one test. Give each test a name that says what it checks.
4. Run the tests and fix any mistakes in them.
5. Don't change anything outside `tests/`.

Write tests for requirements/REQ-NN.md

When the tests are written, review them yourself:

Review the tests against the requirement. Your job is to find what they would miss.

1. Read the requirement, the module and the tests.
2. Take each acceptance criterion in turn. Ask how the code could break that rule, and whether any test would fail if it did.
3. Look for tests that would pass even when the code is wrong.
4. List every gap: the criterion, the mistake that would slip through, and the test that would catch it. Most serious first. If there are no gaps, say so.

Then fix every gap you found in the tests.
