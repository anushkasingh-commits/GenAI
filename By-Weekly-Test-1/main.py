import json

from rag import answer

QUESTIONS = [
    'What is the cliff period and total vesting schedule for Employee Stock Ownership Plans (ESOPs) granted to Band-3 engineers?',
    'Which items are listed on the 4th-floor cafeteria lunch menu for this Friday?',
    'What is the maximum daily hotel-lodging reimbursement limit, in USD, for employee business travel to Tier-1 international cities?',
    'How many weeks of paid paternity leave are full-time employees entitled to, and within what period after the child\'s birth must the leave be taken?',
    "What annual percentage rate (APR) is charged on NovaPay's consumer gold credit card?",
]


def main():
    results = []
    for i, question in enumerate(QUESTIONS, start=1):
        result = answer(question)
        results.append({'id': f'Q{i}', 'question': question, **result})

        print(f'\nQ{i}: {question}')
        print(f'Answer: {result["answer"]}')
        print(f'Sources: {result["sources"]}')

    with open('results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print('\nSaved all outputs to results.json')


if __name__ == '__main__':
    main()