1. Authentication
2. Catalog (Products, Categories, Brands, Models, Collections, Tags, Variants, Options)
   i. query params - search query, filter query, sort query 

3. Inventory
4. Promotions
5. Orders
6. Payments
7. Shipping
8. Returns
9. Notifications - Order placed notification, Return request accepted notification
10. Reviews 
11. Analytics 

- Apps
    - Catalog
        - Products
            - Id - Auto increment
            - Name - Must
            - Slug - Must - But Can be generated from name Auto -> But if it matched with other product slug then make it unique automatic in case no collision happen. for example slug name name-x. and we try to create another product slug name name-x then it will automatic will add to name-x-somthing. so it can unique.
            - Subtitle - Optional
            - Description - Must
            - thumbnail - Optional
            - Price - Must
            - Compare_at_price - Optional
            - Cost - Must
            - Currency - Model -> relationship: ForeignKey - Must

            - Shipping - Model -> relationship: ForeignKey - Optional

            - Category - Model -> relationship: ManyToManyField - Optional

            - Brand - Model -> relationship: ForeignKey - Optional

            - ProductModel - Model -> relationship: ForeignKey -> write model name, description, etc. - Optional

            - Collection - Model -> relationship: ManyToManyField - Optional

            - Tags - Model -> relationship: ManyToManyField - Optional

            - Variants - Model -> relationship: ForeignKey - Optional

            - metadata - json - can add row in admin panel. for example name: "color", value: "red"..

            - is_active - True/False - Default: True
            - created_at - Auto
            - updated_at - Auto

            - Media -> Currently have relation on media model

            - Reviews -> Current have relation on Reviews model

            - Inventory -> Currently have relation on inventory model


        - Media
            - Id
            - Product_Id - Model
            - file - vidoe or image only
            - Alt_Text
            - Position
            - created_at
            - updated_at
        
        - Reviews
            - Id
            - Product_Id - Model -> RelationShip: ForeignKey
            - User_Id - Model
            - Rating 
            - Comment
            - Likes
            - created_at
            - updated_at
        
        - Category
            - Id
            - Name
            - Slug
            - Description
            - thumbnail
            - Parent Child Self Relationship
            - created_at
            - updated_at
        
        - Brand
            - Id
            - Name
            - Slug
            - thumbnail
            - Description
            - created_at
            - updated_at
        
        - ProductModel
            - Id
            - Name
            - Slug
            - Description
            - created_at
            - updated_at

        - Collection
            - Id
            - Name
            - Slug
            - thumbnail
            - Description
            - created_at
            - updated_at

        - Tag
            - Id
            - Name
            - Slug
            - Description
            - created_at
            - updated_at
        
        - Variant
            - Id
            - Product_Id - Model
            - thumbnail
            - SKU
            - Price
            - Compare_at_price
            - Cost
            - Option - Model -> relationship: ManyToManyField -> Constraint: Unique -> cant have same option Twice

            - Inventory - currently have relation with it in its Invetory model
            - Currency - Model -> relationship: ForeignKey -> By Default Inherit from Parent if not selected any.
            - is_active
            - created_at
            - updated_at

        - Option
            - Id
            - Name - model -> relationShip OneToManyField 

            - Value - model -> relationShip OneToManyField

        - Name
            - Id
            - Name
            - created_at
            - updated_at

        - Value
            - Id
            - Value
            - created_at
            - updated_at

            - Currency
            - Id
            - Code
            - Name
            - Symbol
            - created_at
            - updated_at
            
        
    

    - Invetory
        - Inventory
            - Id
            - Product_Id - Model -> relationship: ForeignKey
            - Variant_Id - Model -> relationship: ForeignKey -> Optional
            - Quantity
            - reserved_quantity
            - created_at
            - updated_at


    - Shipping
        - Shipping
            - Id
            - Name
            - Description
            - default_rate
            - inner_zone_rate
            - outer_zone_rate
            - is_active
            - ShippingZone - Model -> relationship: ForeignKey -> Optional
            - created_at
            - updated_at

        - ShippingZone
            - Id 
            - Country
            - Region
            - City
            - created_at
            - updated_at
        
























