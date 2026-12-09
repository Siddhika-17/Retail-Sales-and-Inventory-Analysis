USE cognizant_retail_sql;
CALL place_order(1,1,2,'2026-01-10');
CALL place_order(2,2,1,'2026-01-15');
CALL place_order(1,3,5,'2026-02-03');
CALL place_order(3,4,1,'2026-02-12');

-- Run separately to verify the failure path.
-- CALL place_order(1,2,100,'2026-02-15');
