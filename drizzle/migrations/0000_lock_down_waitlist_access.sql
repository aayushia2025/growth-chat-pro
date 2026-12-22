DROP POLICY IF EXISTS "Check for duplicate emails" ON public.waitlist;
DROP POLICY IF EXISTS "Anyone can join the waitlist" ON public.waitlist;

REVOKE SELECT, UPDATE, DELETE ON public.waitlist FROM anon, authenticated;
GRANT INSERT ON public.waitlist TO anon, authenticated;
GRANT ALL ON public.waitlist TO service_role;

CREATE POLICY "Visitors can submit a valid waitlist entry"
ON public.waitlist
FOR INSERT
TO anon, authenticated
WITH CHECK (
  char_length(email) BETWEEN 3 AND 255
  AND email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
  AND char_length(btrim(full_name)) BETWEEN 2 AND 100
  AND role_type IN ('student', 'job-searching', 'full-time')
  AND (company IS NULL OR char_length(company) <= 100)
  AND cardinality(career_goals) BETWEEN 1 AND 4
  AND career_goals <@ ARRAY['land-job', 'change-role-company', 'career-success', 'max-potential']::text[]
);