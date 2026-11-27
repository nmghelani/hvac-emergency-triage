# Retrieval — model providers' terms on publishing evaluation results (Q9) (retrieved 11/02/2026)

<!-- One librarian run (39 tool calls) for questions.md Q9, asked for six providers' current terms: (a) which terms
     govern a personal paid API account, (b) any clause on benchmarking or publishing evaluation results, (c) output
     ownership and sharing, (d) competing-model restrictions, (e) emergency or high-risk use, (f) dates. Its fetch tool
     returns a small model's extract, so its "no clause found" means none in the extract; the session then read the
     full text of each page with orient/scripts/terms_scan.py (section "Full-text reading" below). One more WebFetch by
     the session: the Anthropic Usage Policy, for the full context of "emergency services" and the high-risk areas.
     Reading terms accepts nothing (brief ground rule 6). Quotes under 15 words (SRC-01). -->

## Queries run
- WebFetch | openai.com/policies/service-terms/, /business-terms/, /usage-policies/, /terms-of-use/, three regional variants, /usage-policies/revisions/1/, www.openai.com/terms | all HTTP 403
- WebFetch | https://cdn.openai.com/osa/openai-services-agreement.pdf | opened; compressed PDF, text not readable by the fetch tool
- WebFetch | developers.openai.com/api/docs/guides/safety-best-practices | read; no terms content
- WebSearch | OpenAI services agreement and usage policies (2 queries) | snippets only, no OpenAI page opened, nothing cited
- WebFetch | anthropic.com/legal/commercial-terms; /legal/aup (twice by the librarian, once by the session); /legal/consumer-terms | read
- WebFetch | ai.google.dev/gemini-api/terms (301 to aistudio.google.com/docs/terms); developers.google.com/terms; aistudio.google.com/docs/usage-policies; policies.google.com/terms/generative-ai/use-policy | read
- WebFetch | mistral.ai/terms (301 to legal.mistral.ai/terms); /terms/commercial-terms-of-service; /terms/additional-terms; /terms/usage-policy | read
- WebFetch | x.ai/legal/terms-of-service-enterprise, /terms-of-service, /acceptable-use-policy | all HTTP 403; docs.x.ai/legal/terms-of-service 404
- WebSearch | xAI API terms | one third-party site only, not a provider page, not used
- WebFetch | cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html; …/deepseek-terms-of-use.html; …/model-algorithm-disclosure.html; api-docs.deepseek.com/quick_start/pricing | read

## Sources retrieved (as the librarian returned them)

### Anthropic
- https://www.anthropic.com/legal/commercial-terms | Commercial Terms of Service | "Effective Jun 17, 2025" | primary | "Services under these Terms are not for consumer use." | (a) the commercial terms govern API use; the customer is "you or the organization you represent" | accessed 11/02/2026
- https://www.anthropic.com/legal/consumer-terms | Consumer Terms | Oct 8, 2025 | primary | "Our Commercial Terms of Service govern your use of any Anthropic API key." | (a) API keys fall under the Commercial Terms | accessed 11/02/2026
- https://www.anthropic.com/legal/commercial-terms | Commercial Terms of Service | Jun 17, 2025 | primary | "(b) owns its Outputs." | (c) the customer owns its Outputs; no clause on publishing outputs in the extract | accessed 11/02/2026
- https://www.anthropic.com/legal/commercial-terms | Commercial Terms of Service | Jun 17, 2025 | primary | "including to train competing AI models" | (d) a use restriction on building competing products, paraphrased by the extract | accessed 11/02/2026
- https://www.anthropic.com/legal/aup | Usage Policy | "Effective Nov 12, 2026", ten days after today; the "See version history" link was not opened | primary | "telecommunication networks, emergency services" | (e) the item sits under the heading "Do Not Compromise Critical Infrastructure" and concerns destroying or disrupting such systems (session's WebFetch) | accessed 11/02/2026
- https://www.anthropic.com/legal/aup | Usage Policy | Nov 12, 2026 | primary | "A qualified person must meaningfully review a High-risk AI Recommendation" | (e) the "High-risk Areas" are legal, medical, finance, credit, insurance, housing, employment, education and credentials, healthcare access, public benefits and services, legal status and adjudication (session's WebFetch); no clause on benchmarking or evaluating the models | accessed 11/02/2026

### Google (Gemini API)
- https://aistudio.google.com/docs/terms | Gemini API Additional Terms (redirect from ai.google.dev/gemini-api/terms) | "Effective March 23, 2026" | primary | "for professional or business purposes, not for consumer use." | (a) the API terms; users must be 18 or older; they point to the Google APIs Terms | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "Google won't claim ownership over that content." | (c) Google does not claim the user's content | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "You may not use the Services to develop models that compete with the Services" | (d) | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "Use discretion before relying on, publishing, or otherwise using content provided by the Services." | (b) no benchmarking clause in the extract; this disclaimer is the nearest text | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "You may not use the Services in clinical practice, to provide medical advice" | (e) a medical-use restriction | accessed 11/02/2026
- https://developers.google.com/terms | Google APIs Terms of Service | "Last modified: November 9, 2021" | primary | "Sublicense an API for use by a third party." | (b, d) no benchmarking clause in the extract | accessed 11/02/2026
- https://policies.google.com/terms/generative-ai/use-policy | Generative AI Prohibited Use Policy | "Last Modified: December 17, 2024" | primary | "without human supervision in high-risk domains" | (e) automated decisions in high-risk domains restricted; whether the Gemini API terms incorporate this policy was not confirmed in session 3; they do (Attack session 5, section "Gemini API Additional Terms, full text" below) | accessed 11/02/2026

### Mistral AI
- https://legal.mistral.ai/terms/commercial-terms-of-service | Commercial Terms of Service | "Effective: September 25, 2026" | primary | "If you are an individual consumer, please reference the" | (a) organisations; individuals are referred elsewhere; no page saying which terms cover a personal paid API account was opened | accessed 11/02/2026
- https://legal.mistral.ai/terms/commercial-terms-of-service | same | Sep 25, 2026 | primary | "Customer (i) retains all ownership rights in Customer Data and (ii) owns all Output." | (c) | accessed 11/02/2026
- https://legal.mistral.ai/terms/commercial-terms-of-service | same | Sep 25, 2026 | primary | "that competes with a Mistral AI Product" | (d) described by the extract as limited to image outputs | accessed 11/02/2026
- https://legal.mistral.ai/terms/commercial-terms-of-service | same | Sep 25, 2026 | primary | "substitute for professional advice (e.g., legal, tax, or medical)" | (e) | accessed 11/02/2026
- https://legal.mistral.ai/terms/additional-terms | Additional Product Terms | "Effective: September 25, 2026" | primary | "Mistral AI does not provide any High-Risk AI Systems under the Agreement." | (e) about Mistral's own offerings; no benchmarking clause in the extract | accessed 11/02/2026
- https://legal.mistral.ai/terms/usage-policy | Usage Policy | June 11, 2026 | primary | "Content related to activities with high-risk of physical harm" | (e) listed under illegal activities; no emergency item in the extract | accessed 11/02/2026

### DeepSeek
- https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html | Open Platform Terms of Service | "Effective date: April 29, 2026" | primary | "specifically applies to your use of the application programming interface" | (a) the API terms | accessed 11/02/2026
- https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html | same | Apr 29, 2026 | primary | "We assign any rights, title, and interests—if any—in the Outputs" | (c) | accessed 11/02/2026
- https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html | same | Apr 29, 2026 | primary | "training other models (such as model distillation)" | (d) section 4.2 permits it | accessed 11/02/2026
- https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html | same | Apr 29, 2026 | primary | "consult on medical, legal, financial, and other professional issues" | (e) output is not professional advice | accessed 11/02/2026
- https://cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html | Terms of Use (app and services) | "Last Update: March 27, 2026" | primary | "Using the Services for dangerous purposes that may have serious harmful impacts" | (e) prohibited; section 5.4 asks for human review of outputs used in decisions that significantly affect people | accessed 11/02/2026

### OpenAI and xAI
No page opened by the librarian (HTTP 403 on every OpenAI and x.ai terms address; docs.x.ai 404).

## Full-text reading (orient/scripts/terms_scan.py, session 3, 11/02/2026)

The script fetched each page with a browser's user agent (OpenAI and x.ai, which refused the librarian's fetch tool,
answered it) and printed every sentence on benchmarks or publishing results, which terms govern the API, confidential
information, output ownership, competing use and high-risk use. Pages read in full: Anthropic 3, Google 2, Mistral AI
3, DeepSeek 1, OpenAI 5 (the Business Terms address redirects to the Services Agreement), xAI 3. **Not read in full in
session 3:** Google's Gemini API Additional Terms (70 characters of text at aistudio.google.com/docs/terms;
ai.google.dev/gemini-api/terms redirects there; the archive copy holds no terms text). Read in full in Attack session 5:
the page answers a request for HTML only with a 70-character shell, which is what terms_scan.py asked for, and serves
the whole page as Markdown to a request that accepts any type or at '.md' (section "Gemini API Additional Terms, full
text" below). Every librarian quote above was found in the full text except where noted below.

### OpenAI
- https://openai.com/policies/terms-of-use/ | Terms of Use | "Effective: January 1, 2026" | primary | "Our Business Terms govern use of ChatGPT Enterprise, our APIs" | the consumer terms cover services for individuals and send API use to the Business Terms | accessed 11/02/2026
- https://openai.com/policies/services-agreement/ | OpenAI Services Agreement (also served at /policies/business-terms/) | "Effective: January 1, 2026", "Updated: December 1, 2025" | primary | "only applies to use of OpenAI's APIs, ChatGPT Enterprise, ChatGPT Business" | governs API use for "customers who are businesses and developers"; no sentence on benchmarks or publishing results; confidential information is information "disclosed by Discloser to Recipient" that is identified or reasonably understood as confidential, and includes Customer Content (input and output) | accessed 11/02/2026
- https://openai.com/policies/services-agreement/ | same | same | primary | "(a) retains all ownership rights in Input; and (b) owns all Output." | output ownership | accessed 11/02/2026
- https://openai.com/policies/services-agreement/ | same | same | primary | "use Output to develop artificial intelligence models that compete" | a restriction, "except for a Permitted Exception" | accessed 11/02/2026
- https://openai.com/policies/usage-policies/ | Usage Policies | "Effective: November 20, 2026", a date after today | primary | "You may use OpenAI models for research, software development, model evaluation and benchmarking" | the only page of the six providers that names benchmarking, and it permits it, "within these boundaries" | accessed 11/02/2026

### Anthropic
- https://www.anthropic.com/legal/consumer-terms | Consumer Terms | "Oct 8, 2025" | primary | "Our Commercial Terms of Service govern your use of any Anthropic API key" | on the page, as re-read by WebFetch in session 3, followed by "the Anthropic Console, or any other Anthropic offerings that reference the Commercial Terms"; the librarian's version ended "API key." where the page has a comma, which is why the scan reports it not found | accessed 11/02/2026
- https://www.anthropic.com/legal/commercial-terms | Commercial Terms of Service | Jun 17, 2025 | primary | "The parties may share information that is identified as confidential, proprietary, or similar" | section E.1: confidential information is what the parties share marked or reasonably understood as such; nothing deems performance information confidential | accessed 11/02/2026
- https://www.anthropic.com/legal/commercial-terms | Commercial Terms of Service | Jun 17, 2025 | primary | "access the Services to build a competing product or service" | the competing-use restriction in full continues "including to train competing AI models or resell the Services"; no sentence on benchmarks or publishing results | accessed 11/02/2026
- https://www.anthropic.com/legal/aup | Usage Policy | "Effective Nov 12, 2026", a date after today | primary | "interpreting an individual's symptoms or test results to triage" | listed under the high-risk area Medical, where a qualified person must review a recommendation "before it is delivered as advice to an individual who might rely on it" | accessed 11/02/2026

### Google
- https://developers.google.com/terms | Google APIs Terms of Service | "Last modified: November 9, 2021" | primary | "could lead to death, personal injury, or environmental damage" | prohibits using the APIs for activities where their use or failure could lead to these; no sentence on benchmarks or publishing results | accessed 11/02/2026
- https://developers.google.com/terms | same | same | primary | "Google confidential information does not include information that you independently developed" | section 4(b)(2): Google confidential information is what is marked or would normally be considered confidential, and must not be disclosed without consent; nothing names performance information (WebFetch, session 3) | accessed 11/02/2026

### Mistral AI
- https://legal.mistral.ai/terms/commercial-terms-of-service | Commercial Terms of Service | "Effective: September 25, 2026" | primary | "technical, operational, or commercial information (including performance information)" | listed in "The Confidential Information of Mistral AI"; confidential information is defined as information "disclosed by either party" to the other, and excludes what "is independently developed by the Receiving Party" | accessed 11/02/2026
- https://legal.mistral.ai/terms/commercial-terms-of-service | same | same | primary | "Customer may not use image Outputs to develop or train any image generation product" | the competing-use restriction is limited to image outputs | accessed 11/02/2026

### xAI (the pages name the company SpaceX Super Intelligence LLC, "SpaceXSI")
- https://x.ai/legal/terms-of-service-enterprise | Terms of Service — Enterprise | "Updated: October 27, 2026" | primary | "performance information relating to the Services" | "Without any marking or further designation", deemed SpaceXSI's Confidential Information, which the receiving party will "not disclose" to third parties except as listed; the agreement is with "the business customer" | accessed 11/02/2026
- https://x.ai/legal/terms-of-service | Terms of Service — Consumer | "Updated: October 27, 2026" | primary | "SpaceXSI's other services for individuals" | the consumer terms cover Grok and services for individuals; no page read says which terms cover an individual's API account | accessed 11/02/2026
- https://x.ai/legal/acceptable-use-policy | Acceptable Use Policy | "Effective: August 14, 2026" | primary | "products or services that compete with SpaceXSI, whether directly or indirectly" | forbids using the Service or any Output to develop competing models, products or services | accessed 11/02/2026

### DeepSeek
- https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html | Open Platform Terms of Service | "Effective date: April 29, 2026" | primary | (no new quote) | full text: no sentence on benchmarks or publishing results and no definition of confidential information | accessed 11/02/2026

## Gemini API Additional Terms, full text (attack/scripts/gemini_terms_read.py, Attack session 5, 11/02/2026)

The script made 14 requests; 8 held the page (the served page asked for any type or for Markdown, the '.md' and
'.md.txt' copies, the old ai.google.dev address and its two copies, and the '.md' address listed in the site's
llms.txt), each with the same date line, 7 of them with the same 3,289 words (the old address's '.md.txt' copy has
3,212) (attack/scripts/gemini_terms_read.py). The script printed all 77 sentences, and the session read them. The five quotes the librarian
returned are in it word for word, 5 of 5. Reading terms accepts nothing (brief ground rule 6); what follows is a
reading of contract text, not legal advice.
- https://aistudio.google.com/docs/terms | Gemini API Additional Terms of Service | "Effective March 23, 2026" | primary | (no quote) | the whole page holds no sentence on benchmarks, performance results or publishing evaluation results (topic M: 0 sentences) | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "Do not submit sensitive, confidential, or personal information to the Unpaid Services." | the only use of "confidential" on the page; it defines no confidential information, so the Google APIs Terms' definition (section 4(b), read in session 3, naming no performance information) is the one that applies | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "quality and performance metrics" | the only "performance" on the page outside the robotics section: an item in the usage details Google collects from Paid Services, not a duty on the customer | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "which provides additional details about appropriate conduct when using the Services" | said of the Prohibited Use Policy, which the user "must comply with" in addition to the API Terms' prohibitions; this settles session 3's open point: the Gemini API terms take in the Generative AI Prohibited Use Policy and its high-risk clause above | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "You may not use the Services in clinical practice, to provide medical advice" | the sentence continues "or in any manner that is overseen by or requires clearance or approval from a medical device regulatory agency"; it stands under Use Restrictions | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "Don't rely on the Services for medical, mental health, legal, financial" | under Disclaimers, with "Use discretion before relying on, publishing, or otherwise using content provided by the Services", which advises and does not forbid | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "to not use the Robotics Models for safety-critical applications or work" | the page's only safety-critical restriction, limited to models that control robotic hardware (section Hardware Safety) | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "accessing the API through a Cloud Project associated with an active billing account" | the condition under which Gemini API use is a Paid Service; on Unpaid Services Google uses prompts and responses to improve its products and "human reviewers may read, annotate, and process your API input and output"; on Paid Services it does not use them to improve products and logs them for a limited period to detect policy violations | accessed 11/02/2026
- https://aistudio.google.com/docs/terms | same | Mar 23, 2026 | primary | "Previous versions of these Additional Terms are" | the page links an archive of earlier versions; not opened, as v0.1 needs the version in force when Nevil accepts | accessed 11/02/2026

**Reading for Q9.** Google's terms for the Gemini API, now read in full with the Google APIs Terms and the Prohibited
Use Policy (session 3), have no clause on publishing evaluation results and no confidentiality clause that names
performance information. Three clauses bear on a triage test: the bar on use "to provide medical advice" (Additional
Terms), the bar on uses whose failure could lead to death or injury (APIs Terms), and the Prohibited Use Policy's high-risk
clause (automated decisions without human supervision). The record reads all three as not reaching a test on fictional calls whose replies go
to no caller and decide nothing about anyone. That is the same reading section 19.5 of the spec gives the Anthropic
clause, and it is Nevil's to weigh when he accepts the terms. Running the baseline on a billed Cloud Project keeps the
fictional calls out of human review and product training; spec section 19.6's prices are paid-tier prices.
[settled: what the page said on 11/02/2026, by full text on 8 of 14 requests; contested in kind: the reach of the medical
and safety clauses, a reading of contract text]

## Not found (librarian)
- OpenAI (a)–(f) and xAI (a)–(f): every provider page refused; nothing quoted.
- Anthropic (b), Google (b), Mistral (b), DeepSeek (b): no benchmarking or publishing clause in the extracts.
- Which terms cover an individual's personal paid account at Google and Mistral: no page says.
