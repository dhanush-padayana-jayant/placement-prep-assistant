"""Seed question bank: (topic, difficulty, question, model_answer).

Model answers are short reference answers written for this project. The
matcher compares a student's answer with them by word overlap, so each one
uses the standard terms an interviewer would listen for.
"""

QUESTIONS = [
    # ---------------- SQL ----------------
    ("SQL", "Easy",
     "What is the difference between WHERE and HAVING?",
     "WHERE filters individual rows before grouping happens, so it cannot use aggregate functions. "
     "HAVING filters groups after GROUP BY, so it can use aggregates such as COUNT, SUM or AVG. "
     "For example WHERE salary > 1000 removes rows first, then HAVING COUNT(*) > 5 keeps only large groups."),
    ("SQL", "Easy",
     "What is a primary key and how is it different from a unique key?",
     "A primary key uniquely identifies each row in a table. It cannot be NULL and a table has only one primary key. "
     "A unique key also enforces uniqueness but can allow a NULL value, and a table can have several unique keys. "
     "Both create an index to enforce the constraint."),
    ("SQL", "Easy",
     "What is the difference between DELETE, TRUNCATE and DROP?",
     "DELETE removes selected rows using a WHERE clause, is logged row by row and can be rolled back. "
     "TRUNCATE removes all rows quickly and resets the table, with no WHERE clause. "
     "DROP removes the whole table including its structure, data and indexes."),
    ("SQL", "Medium",
     "Explain INNER JOIN, LEFT JOIN and FULL OUTER JOIN.",
     "INNER JOIN returns only rows that have matching values in both tables. "
     "LEFT JOIN returns all rows from the left table and the matching rows from the right table, with NULL where there is no match. "
     "FULL OUTER JOIN returns all rows from both tables, with NULL on the side that has no match."),
    ("SQL", "Medium",
     "What is normalization? Briefly explain 1NF, 2NF and 3NF.",
     "Normalization organizes tables to reduce redundancy and avoid update anomalies. "
     "1NF means every column holds atomic values with no repeating groups. "
     "2NF means the table is in 1NF and every non-key column depends on the whole primary key, with no partial dependency. "
     "3NF means it is in 2NF and non-key columns depend only on the key, with no transitive dependency."),
    ("SQL", "Medium",
     "How would you find the second highest salary from an Employee table?",
     "Use a subquery: SELECT MAX(salary) FROM Employee WHERE salary < (SELECT MAX(salary) FROM Employee). "
     "Another way is the window function DENSE_RANK() ordered by salary descending and keep rank 2. "
     "You can also use ORDER BY salary DESC with LIMIT 1 OFFSET 1, which handles duplicates only with DISTINCT."),
    ("SQL", "Medium",
     "What is the difference between RANK, DENSE_RANK and ROW_NUMBER?",
     "All three are window functions used with OVER and ORDER BY. ROW_NUMBER gives a unique sequential number to every row. "
     "RANK gives the same rank to ties and then skips numbers, so the ranks can have gaps. "
     "DENSE_RANK gives the same rank to ties without gaps."),
    ("SQL", "Medium",
     "What is an index? What are its advantages and disadvantages?",
     "An index is a data structure, usually a B-tree, that lets the database find rows faster without scanning the whole table. "
     "It speeds up SELECT queries, joins and sorting on the indexed columns. "
     "The disadvantages are extra storage and slower INSERT, UPDATE and DELETE because the index must also be updated."),
    ("SQL", "Hard",
     "Explain ACID properties of a transaction.",
     "ACID stands for atomicity, consistency, isolation and durability. Atomicity means a transaction happens completely or not at all. "
     "Consistency means the database moves from one valid state to another and keeps its constraints. "
     "Isolation means concurrent transactions do not interfere with each other. "
     "Durability means committed changes survive a crash."),
    ("SQL", "Medium",
     "What is the difference between a CTE and a subquery?",
     "A CTE is a named temporary result defined with the WITH keyword and used in the main query. "
     "It makes complex queries easier to read, can be reused several times in the same query and supports recursion. "
     "A subquery is nested inside another query, is often harder to read when deep and cannot be referenced by name."),
    ("SQL", "Hard",
     "How do you find duplicate rows in a table?",
     "Group by the columns that define a duplicate and use HAVING COUNT(*) > 1. "
     "For example SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1. "
     "To delete the extra copies, use ROW_NUMBER() partitioned by those columns and remove rows with a number greater than 1."),
    ("SQL", "Easy",
     "What is the difference between UNION and UNION ALL?",
     "UNION combines the results of two queries and removes duplicate rows, which needs extra sorting work. "
     "UNION ALL combines the results and keeps all duplicates, so it is faster. "
     "Both need the same number of columns with compatible data types."),

    # ---------------- Python ----------------
    ("Python", "Easy",
     "What is the difference between a list and a tuple?",
     "A list is mutable, so you can add, remove or change elements after creation, and it uses square brackets. "
     "A tuple is immutable and cannot be changed once created, and it uses parentheses. "
     "Tuples are slightly faster, use less memory and can be used as dictionary keys because they are hashable."),
    ("Python", "Easy",
     "What is the difference between a list and a set?",
     "A list is an ordered collection that allows duplicate elements and supports indexing. "
     "A set is an unordered collection of unique elements with no indexing. "
     "Checking membership in a set is fast, on average constant time, because it uses hashing."),
    ("Python", "Medium",
     "What are decorators in Python?",
     "A decorator is a function that takes another function and returns a new function that adds behaviour without changing the original code. "
     "It is applied with the @ syntax above the function definition. "
     "Common uses are logging, timing, authentication and caching, and functools.wraps keeps the original function name."),
    ("Python", "Medium",
     "Explain generators and the yield keyword.",
     "A generator is a function that uses yield to produce values one at a time and pauses its state between calls. "
     "It is lazy, so it does not build the full list in memory, which saves memory for large data. "
     "You iterate over it with a for loop or next(), and once exhausted it cannot be reused."),
    ("Python", "Medium",
     "What is the difference between deep copy and shallow copy?",
     "A shallow copy creates a new outer object but the nested objects are still shared references with the original. "
     "A deep copy recursively copies everything, so the new object is fully independent. "
     "Use copy.copy for a shallow copy and copy.deepcopy for a deep copy."),
    ("Python", "Medium",
     "What are *args and **kwargs?",
     "*args collects any number of extra positional arguments into a tuple. "
     "**kwargs collects any number of extra keyword arguments into a dictionary. "
     "They let a function accept a flexible number of arguments, and they must appear after the normal parameters."),
    ("Python", "Hard",
     "What is the Global Interpreter Lock (GIL)?",
     "The GIL is a mutex in CPython that allows only one thread to execute Python bytecode at a time. "
     "It means multithreading does not give real parallelism for CPU-bound work, though it still helps for I/O-bound tasks. "
     "For CPU-bound work you can use multiprocessing, which runs separate processes with their own interpreter."),
    ("Python", "Easy",
     "Is Python interpreted or compiled? Explain.",
     "Python source code is first compiled to bytecode, and then the Python virtual machine interprets that bytecode. "
     "So it is usually called an interpreted language, and the bytecode is cached in pyc files. "
     "Because it is dynamically typed and interpreted, it is slower than compiled languages like C but quicker to develop with."),
    ("Python", "Medium",
     "What is the difference between == and is?",
     "The == operator compares whether two objects have equal values. "
     "The is operator checks identity, meaning whether both names refer to the same object in memory. "
     "Two equal lists are == but not the same object, so is returns False unless they are one object. Use is for None checks."),
    ("Python", "Medium",
     "What is a list comprehension? Give an example.",
     "A list comprehension is a short syntax to build a new list from an iterable, with an optional condition. "
     "For example [x * x for x in range(10) if x % 2 == 0] gives squares of even numbers. "
     "It is usually shorter and faster than a for loop with append, but should stay readable."),
    ("Python", "Hard",
     "How does memory management and garbage collection work in Python?",
     "Python uses reference counting, where each object tracks how many references point to it and is freed when the count reaches zero. "
     "A cyclic garbage collector also detects reference cycles that counting alone cannot free. "
     "Memory is managed in a private heap by the Python memory manager."),
    ("Python", "Easy",
     "What is the difference between a function and a method?",
     "A function is a block of reusable code defined with def and called independently. "
     "A method is a function that belongs to a class or object and is called on an instance, receiving self as its first argument. "
     "So every method is a function, but not every function is a method."),

    # ---------------- HR ----------------
    ("HR", "Easy",
     "Tell me about yourself.",
     "Give a short structured summary of present, past and future. Start with my current education and main skills, "
     "then mention relevant projects and internships or achievements, and finally explain why I am interested in this role. "
     "Keep it to about one to two minutes and relevant to the job."),
    ("HR", "Easy",
     "What are your strengths and weaknesses?",
     "Pick strengths that are relevant to the role and back each with a real example, such as quick learning or problem solving. "
     "For a weakness, choose a genuine but non-critical one and explain the steps I am taking to improve it. "
     "Be honest and show self-awareness and growth."),
    ("HR", "Easy",
     "Why should we hire you?",
     "Match my skills and projects to the requirements of the job. Highlight the technical skills, the ability to learn quickly "
     "and a relevant project or result as evidence. Show enthusiasm and explain the value I can add to the team."),
    ("HR", "Easy",
     "Why do you want to join our company?",
     "Show that I researched the company, its products, values and work culture. "
     "Explain how the role matches my skills and career goals, and what I can learn and contribute. "
     "Avoid generic answers about salary or brand name only."),
    ("HR", "Medium",
     "Where do you see yourself in five years?",
     "Show ambition that is realistic and aligned with the company. I want to grow technically, take on more responsibility "
     "and become a strong contributor or lead in my field. I want to keep learning and add value to the organization."),
    ("HR", "Medium",
     "Describe a challenging situation you faced and how you handled it.",
     "Use the STAR method: situation, task, action and result. Describe the context and my responsibility briefly, "
     "explain the specific actions I took, and finish with a measurable result and what I learned. "
     "Focus on my own contribution and show problem solving."),
    ("HR", "Medium",
     "How do you handle pressure or tight deadlines?",
     "I prioritize tasks by importance and urgency, break the work into smaller steps and plan my time. "
     "I communicate early with the team if there is a risk, stay calm and focus on what I can control. "
     "Give an example where I met a deadline."),
    ("HR", "Medium",
     "Tell me about a time you worked in a team and faced a conflict.",
     "Describe the situation and the disagreement, then how I listened to the other person, "
     "communicated respectfully and focused on the shared goal. Explain how we reached a compromise or solution "
     "and the result for the team, using the STAR format."),
    ("HR", "Easy",
     "Are you willing to relocate or work in shifts?",
     "Answer honestly and positively. Explain that I am flexible and open to relocation or shifts if the role needs it, "
     "and mention any real constraints clearly. Show that I understand the job requirements and am committed to it."),
    ("HR", "Medium",
     "What was your most significant project and what did you learn from it?",
     "Briefly explain the problem, my role, the tools and technologies I used and the result. "
     "Mention one technical challenge I solved and what I would improve. "
     "Show the skills I gained, such as teamwork, debugging and delivering something that works."),
]
