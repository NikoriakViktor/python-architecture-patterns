---
title: "Cloud Cost Estimate in Python and an ADR Example"
description: "A cloud bill in Python: a server, a PaaS, containers and functions for a cafe chain. Hidden meters, the price of your time and an ADR with a review condition."
---

# Cloud Cost Estimate in Python and an ADR Example

"Functions are the cheapest, you pay only for requests," says Anna. "A server is the cheapest, its price does not grow," says Maksym. Solomiia reads them a question from Iryna’s old email: "So how much a month?" Both are silent.

Anna wrote the units beside both prices.

“One of us quoted a second, the other a month. How did we manage to compare them?”

> Use the same order calendar. What still costs money on a day without customers?

“I’ll price both options for the same month, including idle time and data transfer. Then I’ll double the order count and revisit the choice.”

**In short.** A bill is made of **meters**: some things cost money even when nobody visits, some for every request, some for every gigabyte going out. Count them for three loads: zero, today and ten times more. Add your own hours. And write the decision on one page, together with the number after which it must be reviewed. Such a record is called an **ADR**.

Prices come from official pages on 26 December 2026, without taxes. The load is invented for the example. You can run the code and put in your own numbers.

## The naive attempt: compare the price of a server with the price of a request

A million requests to a function cost [$0.20](https://aws.amazon.com/lambda/pricing/), a server costs €30 a month. It seems clear.

> **Predict first:** which parts will make up the bill for functions if the application has a database, an address on the internet, logs and responses of 15 KB? How many of them grow together with requests?

Put four questions to every part of the system:

1. How much do I pay when nobody visits?
2. How much for every request?
3. How much for a gigabyte going out?
4. What will stop the meter?

## Counting all the meters

A cafe chain: 5,000 orders a day, about 40 requests for each. That is 6 million requests a month, 0.15 seconds and 15 KB each. The database is 20 GB.

```python
HOURS = 720
EURO = 1.0695                                       # ECB rate on 24 December 2026


def over(amount, free):
    return max(0, amount - free)                    # the free part is not counted


def server(m, gb, disk):
    return 30.49 * 1.20 * EURO                      # CPX32 and 20% for backups, traffic included


def paas(m, gb, disk):
    return 25 + 2 * 25 + 55 + disk * 0.30 + over(gb, 25) * 0.15


def containers(m, gb, disk):
    seconds = m * 1e6 * 0.15
    compute = over(seconds, 180_000) * 0.000024 + over(seconds, 360_000) * 0.0000025
    return compute + over(m, 2) * 0.40 + gb * 0.12 + HOURS * 0.106 + disk * 0.35


def functions(m, gb, disk):
    compute = over(m * 1e6 * 0.15 * 0.5, 400_000) * 0.0000166667     # 512 MB of memory
    door = over(m, 1) * 0.20 + m * 1.20                              # requests and API Gateway
    logs = over(m, 5) * 0.63                                         # 1 KB of logs per request
    return compute + door + logs + over(gb, 100) * 0.09 + HOURS * 0.037 + disk * 0.137


def functions_nat(m, gb, disk):
    return functions(m, gb, disk) + HOURS * (0.052 + 0.005) + 20 * 0.052


print(f"{'million requests':<18}", *(f"{m:5}" for m in (0, 6, 60)))
for name, price in [("server", server), ("PaaS", paas), ("containers", containers),
                    ("functions", functions), ("functions + NAT", functions_nat)]:
    bills = [price(m, gb=m * 15, disk=20) for m in (0, 6, 60)]
    print(f"{name:<18}", *(f"{bill:5.0f}" for bill in bills))
```

```text
million requests       0     6    60
server                39    39    39
PaaS                 136   146   267
containers            83   114   448
functions             29    39   288
functions + NAT       71    81   330
```

The sums are in dollars a month. Prices: [Hetzner](https://www.hetzner.com/cloud/regular-performance/), [Render](https://render.com/pricing), [Cloud Run](https://cloud.google.com/run/pricing) with a [Neon](https://neon.com/docs/introduction/plans) database, [Lambda](https://aws.amazon.com/lambda/pricing/) with [API Gateway](https://aws.amazon.com/api-gateway/pricing/) and [RDS](https://aws.amazon.com/rds/postgresql/pricing/) in Frankfurt.

Now read the table slowly, there are four surprises in it.

- **Zero requests does not mean zero money.** The database, the address and the server are counted every hour.
- **At 6 million, functions and the server came out equal.** Both men were right, only at different loads.
- **NAT doubled the bill for functions.** It is a gateway through which a private network reaches the internet. It costs money [for every hour and every gigabyte](https://aws.amazon.com/vpc/pricing/), and nobody mentioned it in the talk about "paying for requests".
- **At 60 million, the functions themselves are the smaller part of the bill.** Their computing costs about $68 out of $288. The rest is API Gateway, traffic, logs and the database.

### What the table does not say

- The rows are **not equal**. You look after the server yourself, and its failure stops everything. The databases are of different sizes. Containers are counted for the worst case, as if requests never overlapped in time.
- $39 for 60 million is a price, not a promise that the server will cope. Endurance is measured with a load test.
- Prices age. Hetzner changed them several times in 2026, most recently [in November](https://www.hetzner.com/pressroom/price-reduction-cloud-servers-in-helsinki-now-15-percent-cheaper/). So put a date and links next to the calculation.

## Add your own hours

The PaaS costs $107 a month more than the server. Is that a lot?

```python
difference = 146 - 39
hour = 40                                           # what your hour costs, put in your own number
print("the difference pays off at", round(difference / hour, 1), "h a month")
```

```text
the difference pays off at 2.7 h a month
```

If updates, backups, monitoring and one bad evening take more than that, the PaaS is cheaper. If you look after a server anyway and know how to restore a database, the server is cheaper. The answer depends on people, not only on prices.

By the same logic, what a small team should most often pay for is a **managed database**: the web part is easy to raise from an image, and lost data is not.

And what about those who left the cloud? 37signals cut its yearly bill [from $3.2 to $1.3 million](https://world.hey.com/dhh/our-cloud-exit-savings-will-now-top-ten-million-over-five-years-c7d9b5bd). In the same post it admits that the new hardware fitted into racks it already had. This is evidence for a large, steady load with your own team, not for a cafe.

## What will stop the meter

A budget alert is a letter, not a brake. [AWS Budgets](https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/) reports that a threshold was passed, and to stop anything you have to set up an action separately. Google has separate [budgets with a spend cap](https://docs.cloud.google.com/billing/docs/how-to/budgets-spend-caps) that pause a service. On the first day do four things:

- an alert at half of the sum you are not afraid to lose;
- a maximum number of copies for every service;
- a retention period for logs;
- a list of what always runs: databases, gateways, addresses, switched-off servers. Things that are switched off can cost money too.

## A decision that explains itself

A year later a new developer comes and asks: "Why a PaaS, if a server is almost four times cheaper?" If the reason is not written anywhere, all that is left is to agree blindly or to [change it blindly](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions). That is how Michael Nygard explained the value of such records when he proposed the ADR format: title, context, decision, status, consequences.

> **Predict first:** should every decision be recorded like this? The size of a server? The database engine? The name of a queue?

Record what is **expensive to undo**. Jeff Bezos called [reversible decisions](https://www.aboutamazon.com/news/company-news/2016-letter-to-shareholders) two-way doors: a light process is enough for them.

| Easy to undo: decide in minutes | Expensive to undo: write an ADR |
|---|---|
| the size of a server, the number of copies | the database engine and the data model |
| where to run an ordinary container | one provider's API all over the code |
| the log service, CI | the region where personal data lives |
| monthly payment | a contract for one or three years |
| folders inside the repository | the public API, the domain, the way people log in |

Here is the "Smachno" record, the file `docs/decisions/0005-paas.md` next to the code:

```markdown
# 5. The cafe chain API runs on a PaaS with managed PostgreSQL

**Status:** accepted on 26 December 2026. Confidence: medium.

**Context.** 6 million requests a month, two developers, nobody on call at night.
Estimate per month: server $39, functions $39–81, containers $114, PaaS $146.

**Decision.** A PaaS and managed PostgreSQL. The application stays an ordinary container.

**Rejected.** One server: none of us has restored a database under pressure.
Functions: we have a worker and a WebSocket.

**Consequences.** We pay $107 more than for a server and do not look after the system.
We depend on one provider's prices. Moving: a database backup and the same image elsewhere.

**Review if** the bill passes $400 or more than 500 GB a month goes out.
```

Four small things make the record useful. There are **numbers**, so they can be checked. There is what was **rejected**, with the reason. Among the consequences there are **bad** ones. And there is a **review condition** instead of "we will come back to it some day". [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record) recording your confidence as well.

An old record is not rewritten. A new decision gets a new number, and the status of the old one becomes "superseded by decision 9". Otherwise the answer to why it was once different disappears.

### Code can check the condition

```python
LIMITS = {"bill, $": 400, "traffic, GB": 500}       # from decision 5


def to_review(measured):
    return [name for name, limit in LIMITS.items() if measured[name] > limit]


print("December:", to_review({"bill, $": 146, "traffic, GB": 90}))
print("July:", to_review({"bill, $": 231, "traffic, GB": 640}))
```

```text
December: []
July: ['traffic, GB']
```

Put such a check on a monthly schedule, and the decision will remind you of itself. In the same way [tests guard the borders of layers](agent_codebase.md): a rule that a machine checks is not forgotten.

## When counting is unnecessary

A family application for five people costs from nothing to about $13 a month whatever you choose. An hour of comparing costs more than a year of the difference. Choose what is easier to look after, and make a backup of the database.

## Check your understanding

<details markdown="1">
<summary>Nobody has opened an application in functions for a month, and the bill is $71. Where from?</summary>

The functions really cost nothing. The money went to the database and the NAT gateway: they are counted every hour, whatever the requests. So the first question to every part is "how much does this cost when nobody visits?"

</details>

<details markdown="1">
<summary>Why count a load ten times bigger if it does not exist yet?</summary>

To see which meter grows fastest. Today containers cost $114, and at 60 million $448: at the same prices the order of the options is different. That is not a reason to overpay now but a ready number for the review condition.

</details>

<details markdown="1">
<summary>A decision turned out to be wrong. Why not correct the old ADR?</summary>

It explains what the team knew then and why it built things that way. Without it the next developer will propose the same thing again. The new record links to the old one and says what has changed.

</details>

**Change one requirement.** The cafe adds photos of dishes, 2 MB for every view of the menu. Which meter grows first? Change `gb` in the calculation and see whether the condition from decision 5 fires.

**What comes next.** The cloud part is complete. The application is running, protected and counted. Time to add [a language model](llm_port.md) to it, one more external dependency with its own meter.

<!-- links -->

## Related pages and links

- **In this book:** [Where to run the application](where_to_run.md) · [When the cloud goes down](cloud_failures.md) · [Which database to choose](choose_database.md) · [Architecture rules as tests](agent_codebase.md)
- **Prices:** [Hetzner](https://www.hetzner.com/cloud/regular-performance/) · [Render](https://render.com/pricing) · [Neon](https://neon.com/docs/introduction/plans) · [Cloud Run](https://cloud.google.com/run/pricing) · [AWS Lambda](https://aws.amazon.com/lambda/pricing/) · [AWS traffic](https://aws.amazon.com/ec2/pricing/on-demand/)
- **About ADRs:** [Documenting Architecture Decisions (Nygard)](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions) · [adr.github.io](https://adr.github.io/) · [the MADR template](https://adr.github.io/madr/)
