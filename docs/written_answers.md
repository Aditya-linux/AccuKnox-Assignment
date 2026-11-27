# Written Answers

Name: Aditya Nishad

**Contents**

- [Problem Statement 1 (questions 4 and 5): links to my code](#problem-statement-1-questions-4-and-5)
- [Problem Statement 2](#problem-statement-2)
    - [1. Self rating](#1-self-rating)
    - [2. Key architectural components of an LLM based chatbot](#2-key-architectural-components-of-an-llm-based-chatbot)
    - [3. Vector databases](#3-vector-databases)
- [Problem Statement 3: project I am proud of](#problem-statement-3)
- [Assumptions](#assumptions)

---

## Problem Statement 1 (questions 4 and 5)

**Most complex Python code I have written:**
[ArthVedaAI / finbert-service](https://github.com/Aditya-linux/ArthVedaAI/tree/master/finbert-service)

This is the Python backend of my ArthVeda AI project. It is a FastAPI service that loads
the FinBERT model, classifies financial news as bullish, bearish or neutral, and
scores long SEC reports section by section. The same folder has the training
script and the benchmark evaluation script.

**Most complex database code I have written:**
[Tap-Pay pull request #24](https://github.com/anuraggdubey/Tap-Pay/pull/24)
(main file: [`002_harden_anon_writes.sql`](https://github.com/anuraggdubey/Tap-Pay/blob/main/supabase/migrations/002_harden_anon_writes.sql))

A Postgres (Supabase) migration that locks down tables which anonymous users
could write to directly. It adds check constraints for names, emails and wallet
addresses, turns on row level security, removes insert rights from the anon
role, and adds a rate limit table with a `security definer` function so that
only the backend function can insert into the waitlist.

The code for the first three questions is in the [`problem_statement_1`](../problem_statement_1) folder.

---

## Problem Statement 2

### 1. Self rating

| Area          | Rating |
|---------------|--------|
| LLM           | A      |
| Deep Learning | B      |
| AI            | B      |
| ML            | B      |

(A = can code independently, B = can code under supervision, C = little or no understanding)

### 2. Key architectural components of an LLM based chatbot

A chatbot built on an LLM is not just "send the question to the model". The model
only knows what it was trained on, it forgets everything between calls, and it will
happily answer things it should not. So most of the work is in the pieces around
the model.

```
                 +-------------------+
   User  ----->  |  Frontend / API   |
                 +---------+---------+
                           |
                 +---------v---------+       +------------------+
                 |   Input checks    |       |  Chat history    |
                 | (auth, filtering) |       |  (memory store)  |
                 +---------+---------+       +---------^--------+
                           |                           |
                 +---------v---------------------------+--------+
                 |              Orchestrator                    |
                 |  builds the prompt, calls tools, calls LLM   |
                 +-----+-------------------+--------------+-----+
                       |                   |              |
              +--------v-------+   +-------v------+  +----v-----+
              |   Retriever    |   |     LLM      |  |  Tools   |
              | (vector DB)    |   | (API / self  |  | (APIs,   |
              |                |   |   hosted)    |  |   DB)    |
              +--------^-------+   +-------+------+  +----------+
                       |                   |
              +--------+-------+   +-------v------+
              | Ingestion job  |   | Output checks|-----> back to user
              | docs -> chunks |   +--------------+
              | -> embeddings  |
              +----------------+        Logging / monitoring sits across all of it
```

The main components:

1. **Frontend / API layer.** The chat window or the REST endpoint the user talks to.
   It handles login, rate limiting and streaming the answer back token by token.

2. **Orchestrator.** The backend code that controls the flow. It takes the user's
   message, collects everything the model needs (system prompt, history, retrieved
   documents), calls the model and decides what to do with the reply. This can be
   plain Python or a framework like LangChain or LlamaIndex.

3. **The LLM itself.** Either a hosted model through an API (OpenAI, Anthropic,
   Gemini) or an open model run in-house (Llama, Mistral). The choice depends on
   cost, speed, quality, and whether the data is allowed to leave the company.

4. **Prompt layer.** The system prompt tells the model who it is, what tone to
   use, and what it must not do. The final prompt is put together from a template:
   instructions + retrieved context + past messages + the new question.

5. **Knowledge / retrieval (RAG).** Company documents are split into small chunks,
   converted into embeddings and stored in a vector database. When a question
   comes in, the most similar chunks are pulled out and added to the prompt. This
   lets the bot answer from private or recent data without retraining the model,
   and it reduces made-up answers because the model can quote real text.

6. **Memory.** The model is stateless, so the conversation has to be stored and
   sent back each time. Usually the last few messages are kept as they are and
   older ones are summarised so the prompt does not get too long.

7. **Tools / function calling.** For anything the model cannot do from text alone
   (check an order status, run a query, create a ticket), the model returns a
   structured request, the backend runs the real function, and the result is fed
   back to the model.

8. **Guardrails.** Checks on the way in and on the way out. Input side: prompt
   injection attempts, personal data, off-topic or abusive requests. Output side:
   leaked secrets, harmful content, answers not backed by the retrieved
   documents. For a security product this layer matters the most, because
   retrieved documents and tool results are also untrusted input.

9. **Logging, monitoring and evaluation.** Every prompt, response, latency and
   token cost is logged. A fixed set of test questions is run whenever the prompt
   or model changes, so we know if quality got better or worse.

**How I would build it, step by step:**

1. Decide what the bot should and should not answer, and collect the documents.
2. Build the ingestion job: clean the documents, chunk them, embed them, store them.
3. Build the basic loop: question -> retrieve top chunks -> build prompt -> call LLM -> answer with sources.
4. Add conversation memory.
5. Add tools if the bot needs to take actions.
6. Add guardrails and access control (a user should only retrieve documents he is allowed to see).
7. Create a test set, measure answer quality, then tune chunk size, number of chunks and the prompt.
8. Deploy with logging and keep reviewing the bad answers.

### 3. Vector databases

**What they are**

A normal database finds rows by exact match (`WHERE name = 'x'`) or by keyword.
That fails when the wording is different but the meaning is the same. "How do I
reset my password" and "I forgot my login credentials" share almost no words.

An embedding model turns a piece of text (or an image, or audio) into a list of
numbers, for example 768 or 1536 of them. Texts with similar meaning get vectors
that are close to each other. A vector database stores these vectors and answers
one question very fast: *given this vector, which stored vectors are nearest to it?*

**How they work**

- **Similarity measure.** Closeness is measured using cosine similarity, dot
  product or Euclidean distance.
- **Approximate search.** Comparing the query with every stored vector is too
  slow for millions of records. So they use approximate nearest neighbour (ANN)
  indexes. The most common one is HNSW, a layered graph where the search hops
  from node to closer node. Another is IVF, which groups vectors into clusters
  and searches only the closest clusters. You lose a little accuracy and gain a
  lot of speed.
- **Metadata filtering.** Every vector is stored with extra fields (source,
  date, owner, tags), so you can ask for "nearest vectors where severity = high".
- **Usual database features.** Insert, update, delete, persistence, replication
  and scaling. This is the difference between a vector database and a plain
  library like FAISS, which is only the index.

**Where they are used:** RAG for chatbots, semantic search, recommendations,
duplicate detection, anomaly detection and image search.

**A hypothetical problem and my choice**

*Problem:* A security team gets thousands of alerts per day from Kubernetes
clusters. Many are repeats of incidents that were solved months ago. I want an
assistant where an engineer pastes a new alert and gets the most similar past
incidents along with how they were fixed. Around 2 to 5 million records, each
with metadata like cluster, namespace, severity and tenant. The data is
sensitive, so it cannot be sent to a third party service.

*Choice:* **Qdrant.**

| Option   | Good                                               | Why I did not pick it here                          |
|----------|----------------------------------------------------|-----------------------------------------------------|
| Pinecone | Fully managed, no operations work                  | Hosted only, sensitive data leaves our environment  |
| Chroma   | Very easy to start with, good for prototypes       | Not meant for millions of records with multi-tenancy |
| pgvector | Just a Postgres extension, SQL joins with other data | Filtered vector search gets slower at this size    |
| Milvus   | Scales to billions of vectors                      | Many moving parts, too heavy for this size          |
| FAISS    | Fastest raw index                                  | A library, no filtering, persistence or API         |
| Qdrant   | Self hosted, strong filtering, simple to run       | Chosen                                              |

Reasons:

1. **Open source and self hosted.** It runs as a single container inside our
   own cluster, so alert data never leaves it.
2. **Filtering is part of the search.** Almost every query here is "similar
   alerts *for this tenant* with *this severity*". Qdrant applies the filter while
   walking the HNSW graph, not after, so results stay accurate and fast.
3. **Multi-tenancy.** Data can be partitioned by tenant inside one collection,
   which is a real requirement for a security product.
4. **Hybrid search.** Alerts contain exact tokens like CVE ids, pod names and
   hashes. Embeddings are weak at exact tokens, so combining keyword search
   with vector search gives better results.
5. **Low running cost.** It is written in Rust, and supports quantization and
   on-disk storage, so a few million vectors fit on a small machine.

If the dataset was small (under a few hundred thousand records) and the team
already ran Postgres, I would pick pgvector instead, simply because one less
system to maintain is worth more than raw speed.

---

## Problem Statement 3

**Project I am proud of:** [TapPay](https://github.com/anuraggdubey/Tap-Pay)
([live site](https://tapxpay.vercel.app))

A non-custodial mobile wallet I co-built. You pay by tapping two phones together
over NFC or by sending to an `@username`, and the payment settles on Monad mainnet.

**Why it is hard:**

1. The receiver's address comes over NFC from another phone, so it is untrusted input, and a wrong or tampered address means money that cannot be brought back.
2. It is non-custodial, so the private key has to stay inside the phone's secure hardware and be unlocked for every payment, with no server that can step in and fix a mistake.
3. The contracts move real money on mainnet, so they need replay protection and have to handle tokens like USDT where the amount received can be less than the amount sent.

---

## Assumptions

- No specific books API was given, so I used the public Open Library search API. It returns title, author and first publish year and needs no API key.
- A book can have more than one author. I store them as one comma separated string to keep a single simple table.
- Publication year can be missing in the API response. It is stored as NULL.
- I could not find a free public API for student test scores, so a small local API (`mock_api.py`) serves the sample data. The chart script works with any URL that returns the same JSON shape.
- The chart is saved as a PNG file and not opened in a window, so the script also runs on a machine with no display.
- In the CSV, email is treated as the unique key for a user. Rows with an empty name or a malformed email are skipped and reported.
- All scripts can be run more than once without creating duplicate rows.
