# Tools used: Claude Sonnet 5 , Google Gemini , Anti- Gravity(Gemini 3.7 Flash ) , Chatgpt (GPT 5.6 Luna)
    Sonnet 5 for ideation and creation of the first implementation files such as Models, Config, Filtering, Fit check, Recommender, init.
    Gemini was used for ideation and a second opinion/alternative solution to Sonnet to find a better recommendation system, also gemini was used for dataset generation ideas.
    Anti - Gravity was used for the actual project development
    GPT 5.6 was used for queries and understanding the project in depth to make informed decisions. used as it was cheaper than the other models

# Development Timeline/ Flow ->

1.  For the planning phase and ideation I used ""claude Sonnet 5 and Google Gemini"". They were used because of their excellent ability of planning out tasks and deep reasoning. Both proposed a similar solution claude made a 4 tier architecture which involved volume filtering, geometric fit check , bin packing for multiple items and box splitting to involve combination of boxes which would work for the worst case scenario.Gemini offered a similar solution involving a weight check , bouding box constraint , volume thresholding and using 3d bin packing 

2.  I reviewed the architecture proposed by the two models and thought that the data models provided by claude  were suited to the task and hence went ahead with it , so the data model consisted of classes such as Product, Box, Order , Order Item , PackingConfig , and a Box Recommendation class.
    I thought that the generated data model class was a good starting point and mapped out to the problem statement requirements pretty well. It calculated the Item Volume , calculated the box volume , raised validation errors in case of inappropriate quantity ammount i.e < 1. The Box recommendation class had labels that were easy to understand -> High in case of passing the tier conditions.

3.  After a more detailed review and discussion with the model I found that implementing Tier 3 and 4 of the proposed architecture would take a lot of time and for around 60 - 80 % of the times the first two tiers were enough in a real world scenario since 60 - 80 % orders are single item orders. This was a huge time saver and I made the decision to only implement the first two tiers. Hence, Tier 1 - Volumetric + weight pre-filter — cheap SQL shortlist of candidate boxes was implemented. Tier 2 - Tier 2	Geometric rotation fit-check per item was implemented.

4.  Decision Pipeline Review ->
    This is the part of the project which makes the judgement and decides which box is the best fit for which item.
    filtering.py -> narrows down boxes with total volume and weight 
    fit_check.py -> verifies if shape actually works.
    recommender.py -> uses filtering and fit checks output to pass an outcome called BoxReccomendation

5.  Django Integration -> 
    Django mvt template along with a fourth layer called services was implemnted.
    settings.py contains app information. especially the packing app where business logic lies and also where models lie which has the migration plan.
    models defines the schema and migration system turns it into actual tables.

    The services layer contains config, filtering, fit check and recommender. Its made for making the project reusable. because the view only takes and gives http requests.

6.  Dataset ->
    Box Catalog (seed_boxes.py)->
    Fabricated dataset according to industry standard cart sizes xxs, xs s , m , l , xl , xxl , flat wide , tall narrow
    Product Catalog (seed_products.py)->
    5 categories small accessory , appearal , electronics , books_media , home_bulky

# Antigravity Development Overview ->

Phase 1 - Virtual Environment Setup , defining dependancies for the project
    Django app initialization 
    Generated the project structure
    configured boxrecommender py
    configured rest framework

Phase 2 - Data Models
    Products , Boxes ,Order and Item Models
    Config and recommendation models 

Phase 3 - Db migrations 
    Executed migrations 
    Built custom admins dashboard

Phase 4 - Data seeding management commands
    seed_boxes.py
    seed_products.py
    seed_orders.py
    seed_edge_cases.py
    
Phase 5 - Algorithmic Layer
    config - central configuration 
    filtering.py - tier 1 filter 
    fit _check.py - tier 2 rotation check 
    recommender py - sets the confidence rate 

Phase 6 - Rest API Layer
    the rest api layer lies in serializers py, views py and urls py 
    contains drf serializers 

Phase 7 - Automated Testing
    test_filtering.py: verifies volume filtering 
    test_fit_check.py: verifies orientation fits
    test_recommender.py: verifies single item high-confidence recommendations 
    test_api.py: tests get and post apis 

# Prompts given ->

claude sonnet 5 ->
1. An e commerce platform has a warehouse team which builds shipping boxes for products.
Each product has a specific dimension and weight and each box which will be used to pack the product has parameters such as internal dimensions , max weight capacity and cost . 
How can we make a Django based system which recommends suitable boxes for orders ? 
I need you to give  me the most viable solutions for this problem statement

2. I need you to give me a summary of the steps involved in this solution, starting from the data model what do each of the classes contain , also explain the next step the core algorithm which consists of 4 tiers and then the Django integration pattern

3. Proposed Architecture plan after review -
data model 
tier 1 + 2 implementation
config driven implementation 
skip the pre compute for now and the rules table as well

4. what optimizations can we implement in this architecture for a quick development and deployment which do not affect the algorithm results by a huge margin

5. Proposed Architecture plan after review -
data model 
tier 1 + 2 implementation
config driven implementation 
skip the pre compute for now and the rules table as well

6. we will go ahead with creating synthetic data for all 
box catalog
product catalog
order data

7. what are the steps for implementation
give me the file structure for the project

8. i need the data model and the the core algorithm implementation

9. explain the tier system of the project precompute if it has been implemented and rule system

10. explain the fit check recommender and filtering system

11. i didnt get the part where u explained why we have used a different layer instead of putting logic in views/models

12. Explain in detail where and how we used fabricated/synthetic data in the project. Identify the exact components, why the data was fabricated, how it was generated or structured, how it flows through the system, and whether it affects the model, calculations, testing, or final results

13. tell the box entries in short


Google gemini->
1. An e commerce platform has a warehouse team which builds shipping boxes for products.
Each product has a specific dimension and weight and each box which will be used to pack the product has parameters such as internal dimensions , max weight capacity and cost .
How can we make a Django based system which recommends suitable boxes for orders ?I need you to give me the most viable solution architecture for this problem statement. 

2. solutions for dataset requirement

Chat gpt 5.6 ->

1. Add a packing_confidence field (high / estimated) to BoxRecommendation so you can distinguish geometrically-verified recommendations from volume-estimated ones. This lets warehouse staff know when to double check, and gives you a natural metric to decide when Tier 3 is actually worth building.

what does this mean in simple terms

2. 3. Precompute instead of computing at request time
Add a periodic Celery beat task (nightly) that recomputes internal_volume_cm3-based box tiers (e.g., group boxes into "Small/Medium/Large/XL" buckets by volume). Then Tier 1 becomes a simple bucket lookup instead of a live SQL scan with .extra().
Cache the entire active box list in memory/Redis on app startup and invalidate only when a Box is saved (via a post_save signal). Box catalogs change rarely — there's no reason to hit Postgres on every order.

explain this part in simple

3. why is a cache necessary to implement

4. Make the safety factor and fit logic config-driven, not code-driven

Store safety_factor, rotation-check tolerance, etc. in a PackingConfig model or Django settings instead of hardcoding. This means:

You can tune fit-accuracy in production without a deploy
Ops/warehouse teams can adjust it themselves based on real packing feedback
You avoid re-architecting when your first safety factor guess turns out wrong

what changes from the normal implementation in this

5. Use a rules table instead of computing rotations at scale

Rather than computing permutations for every request, precompute a Product → Box compatibility matrix as a ManyToMany through table, rebuilt nightly via a batch job (since products and boxes both change slowly relative to order volume). At order time, you're just doing a lookup join, not any geometry — this is a huge latency win with a small freshness tradeoff (new products need a nightly cache refresh, or a fallback live-check if not yet in the matrix).
and this

# Accepted/Rejected Outputs ->
    Accepted:
    1. Accepted the two tier architecture 
    2. Accepted claude's proposed classes for the project data model including the computed property approach for volume.
    3. Confidence labeling design: accepted the high/estimated/none confidence system on BoxRecommendation 
    4. Accepted config-driven safety factor and tolerance tuneable safety factor and fit tolerance are not hard coded
    5. Seperate services layer so business logic remains reusable and views only handle http
    6. Skipping the pre compute: accepted the recommendation to skip pre computed box tiers keeping the tier 1 as a live sql query.
    7. Accepted using Synthetic dataset structure for the box catalog and the 5 product categories
    
    Rejected:
    1. Rejected the tier 3 and 4 as majority orders are single item orders
    2. Rejected a suggested fix. Installing django-filter to make filterset_fields functional instead implemented manual filtering to avoid getting a new dependancy
    3. Rejected celery-based compute / caching 
    4. Rejected product -> box compatibility rules table added additional complexity for a relatively small dataset
    5. Rejected precompute of internal volume as a stored column and kept it as a computed property.

# Mistakes AI made ->
    During the initial review claude stated there was no front end based on requirements.txt, it was based on indirect evidence rather than views.py source which was not uploaded yet. Once views.py was shared it was found that there was a dashboard view function referring to dashboard.html template proving there was indeed a front end which was abandoned with no URL or template file behind it.

    During the planning phase claude and chatgpt over engineered more than the project scope including a proposed celery based nightly pre compute jobs redis caching and a product to box compatibility rule table, It was identified as it added complexity irrelevant to the project scope.

# Code verification ->
    Code was verified through a automated test suite which ran a total of 17 test cases 
    test_filtering.py, test_fit_check.py, test_recommender.py, test_api.py

    After running the seed commands I looked at the data through django admin panel to confirm box/product/order counts matched what the seed scripts intended 
    






