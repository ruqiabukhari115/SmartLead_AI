--
-- PostgreSQL database dump
--

\restrict CX5HqYbx5fHuOhIKJxvmoggFqHZrG0IxkDAxKdIfwfW5foJGaJ2izy1mzj1z8pD

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: activities; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.activities (
    activity_id bigint NOT NULL,
    lead_id bigint NOT NULL,
    activity_type character varying(40) NOT NULL,
    direction character varying(20),
    subject character varying(200),
    details text,
    created_by character varying(100) DEFAULT 'system'::character varying,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: activities_activity_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.activities ALTER COLUMN activity_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.activities_activity_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: appointments; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.appointments (
    appointment_id bigint NOT NULL,
    lead_id bigint NOT NULL,
    appointment_start timestamp with time zone NOT NULL,
    appointment_end timestamp with time zone NOT NULL,
    status character varying(30) DEFAULT 'requested'::character varying NOT NULL,
    meeting_notes text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT appointments_check CHECK ((appointment_end > appointment_start)),
    CONSTRAINT appointments_status_check CHECK (((status)::text = ANY ((ARRAY['requested'::character varying, 'confirmed'::character varying, 'completed'::character varying, 'cancelled'::character varying, 'no_show'::character varying])::text[])))
);


--
-- Name: appointments_appointment_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.appointments ALTER COLUMN appointment_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.appointments_appointment_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: assignment_counters; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.assignment_counters (
    organization_id bigint NOT NULL,
    last_user_id bigint,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: contacts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contacts (
    contact_id bigint NOT NULL,
    organization_id bigint,
    first_name character varying(100) NOT NULL,
    last_name character varying(100),
    email character varying(255),
    phone character varying(30),
    job_title character varying(100),
    marketing_consent boolean DEFAULT false NOT NULL,
    consent_recorded_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: contacts_contact_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.contacts ALTER COLUMN contact_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.contacts_contact_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: follow_up_tasks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.follow_up_tasks (
    task_id bigint NOT NULL,
    lead_id bigint NOT NULL,
    channel character varying(30) NOT NULL,
    scheduled_at timestamp with time zone NOT NULL,
    status character varying(30) DEFAULT 'pending'::character varying NOT NULL,
    message_draft text,
    sent_at timestamp with time zone,
    completed_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT follow_up_tasks_status_check CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'approved'::character varying, 'sent'::character varying, 'completed'::character varying, 'cancelled'::character varying, 'failed'::character varying])::text[])))
);


--
-- Name: follow_up_tasks_task_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.follow_up_tasks ALTER COLUMN task_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.follow_up_tasks_task_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: leads; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.leads (
    lead_id bigint NOT NULL,
    organization_id bigint NOT NULL,
    contact_id bigint NOT NULL,
    service_interest character varying(150),
    lead_source character varying(100),
    budget_min numeric(12,2),
    budget_max numeric(12,2),
    currency character(3) DEFAULT 'PKR'::bpchar NOT NULL,
    urgency character varying(30),
    qualification_score smallint,
    stage_id smallint,
    ai_summary text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    assigned_to bigint,
    CONSTRAINT leads_budget_max_check CHECK (((budget_max IS NULL) OR (budget_max >= (0)::numeric))),
    CONSTRAINT leads_budget_min_check CHECK (((budget_min IS NULL) OR (budget_min >= (0)::numeric))),
    CONSTRAINT leads_check CHECK (((budget_min IS NULL) OR (budget_max IS NULL) OR (budget_max >= budget_min))),
    CONSTRAINT leads_qualification_score_check CHECK (((qualification_score >= 0) AND (qualification_score <= 100)))
);


--
-- Name: leads_lead_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.leads ALTER COLUMN lead_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.leads_lead_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: organizations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.organizations (
    organization_id bigint NOT NULL,
    organization_name character varying(200) NOT NULL,
    website character varying(255),
    industry character varying(100),
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: organizations_organization_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.organizations ALTER COLUMN organization_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.organizations_organization_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: pipeline_stages; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.pipeline_stages (
    stage_id smallint NOT NULL,
    stage_key character varying(40) NOT NULL,
    stage_name character varying(80) NOT NULL,
    sort_order smallint NOT NULL,
    is_closed boolean DEFAULT false NOT NULL,
    is_won boolean DEFAULT false NOT NULL
);


--
-- Name: pipeline_stages_stage_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.pipeline_stages ALTER COLUMN stage_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.pipeline_stages_stage_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: sales_users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sales_users (
    user_id bigint NOT NULL,
    full_name character varying(150) NOT NULL,
    email character varying(255) NOT NULL,
    role character varying(50) DEFAULT 'sales_agent'::character varying NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: sales_users_user_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.sales_users ALTER COLUMN user_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.sales_users_user_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: workflow_runs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.workflow_runs (
    run_id bigint NOT NULL,
    workflow_name character varying(150) NOT NULL,
    execution_status character varying(30) NOT NULL,
    input_reference character varying(150),
    error_message text,
    started_at timestamp with time zone DEFAULT now() NOT NULL,
    finished_at timestamp with time zone,
    CONSTRAINT workflow_runs_execution_status_check CHECK (((execution_status)::text = ANY ((ARRAY['running'::character varying, 'success'::character varying, 'failed'::character varying])::text[])))
);


--
-- Name: workflow_runs_run_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.workflow_runs ALTER COLUMN run_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.workflow_runs_run_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: activities activities_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activities
    ADD CONSTRAINT activities_pkey PRIMARY KEY (activity_id);


--
-- Name: appointments appointments_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.appointments
    ADD CONSTRAINT appointments_pkey PRIMARY KEY (appointment_id);


--
-- Name: assignment_counters assignment_counters_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.assignment_counters
    ADD CONSTRAINT assignment_counters_pkey PRIMARY KEY (organization_id);


--
-- Name: contacts contacts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contacts
    ADD CONSTRAINT contacts_pkey PRIMARY KEY (contact_id);


--
-- Name: follow_up_tasks follow_up_tasks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.follow_up_tasks
    ADD CONSTRAINT follow_up_tasks_pkey PRIMARY KEY (task_id);


--
-- Name: leads leads_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.leads
    ADD CONSTRAINT leads_pkey PRIMARY KEY (lead_id);


--
-- Name: organizations organizations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.organizations
    ADD CONSTRAINT organizations_pkey PRIMARY KEY (organization_id);


--
-- Name: pipeline_stages pipeline_stages_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pipeline_stages
    ADD CONSTRAINT pipeline_stages_pkey PRIMARY KEY (stage_id);


--
-- Name: pipeline_stages pipeline_stages_sort_order_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pipeline_stages
    ADD CONSTRAINT pipeline_stages_sort_order_key UNIQUE (sort_order);


--
-- Name: pipeline_stages pipeline_stages_stage_key_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pipeline_stages
    ADD CONSTRAINT pipeline_stages_stage_key_key UNIQUE (stage_key);


--
-- Name: sales_users sales_users_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sales_users
    ADD CONSTRAINT sales_users_email_key UNIQUE (email);


--
-- Name: sales_users sales_users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sales_users
    ADD CONSTRAINT sales_users_pkey PRIMARY KEY (user_id);


--
-- Name: workflow_runs workflow_runs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.workflow_runs
    ADD CONSTRAINT workflow_runs_pkey PRIMARY KEY (run_id);


--
-- Name: idx_activities_lead; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_activities_lead ON public.activities USING btree (lead_id, created_at DESC);


--
-- Name: idx_appointments_start; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_appointments_start ON public.appointments USING btree (appointment_start);


--
-- Name: idx_follow_up_due; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_follow_up_due ON public.follow_up_tasks USING btree (status, scheduled_at);


--
-- Name: idx_leads_organization; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_leads_organization ON public.leads USING btree (organization_id);


--
-- Name: idx_leads_stage; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_leads_stage ON public.leads USING btree (stage_id);


--
-- Name: unique_contact_email; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX unique_contact_email ON public.contacts USING btree (lower((email)::text)) WHERE (email IS NOT NULL);


--
-- Name: unique_running_workflow; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX unique_running_workflow ON public.workflow_runs USING btree (workflow_name, input_reference) NULLS NOT DISTINCT WHERE ((execution_status)::text = 'running'::text);


--
-- Name: activities activities_lead_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.activities
    ADD CONSTRAINT activities_lead_id_fkey FOREIGN KEY (lead_id) REFERENCES public.leads(lead_id);


--
-- Name: appointments appointments_lead_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.appointments
    ADD CONSTRAINT appointments_lead_id_fkey FOREIGN KEY (lead_id) REFERENCES public.leads(lead_id);


--
-- Name: assignment_counters assignment_counters_last_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.assignment_counters
    ADD CONSTRAINT assignment_counters_last_user_id_fkey FOREIGN KEY (last_user_id) REFERENCES public.sales_users(user_id);


--
-- Name: assignment_counters assignment_counters_organization_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.assignment_counters
    ADD CONSTRAINT assignment_counters_organization_id_fkey FOREIGN KEY (organization_id) REFERENCES public.organizations(organization_id);


--
-- Name: contacts contacts_organization_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contacts
    ADD CONSTRAINT contacts_organization_id_fkey FOREIGN KEY (organization_id) REFERENCES public.organizations(organization_id);


--
-- Name: follow_up_tasks follow_up_tasks_lead_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.follow_up_tasks
    ADD CONSTRAINT follow_up_tasks_lead_id_fkey FOREIGN KEY (lead_id) REFERENCES public.leads(lead_id);


--
-- Name: leads leads_assigned_to_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.leads
    ADD CONSTRAINT leads_assigned_to_fkey FOREIGN KEY (assigned_to) REFERENCES public.sales_users(user_id);


--
-- Name: leads leads_contact_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.leads
    ADD CONSTRAINT leads_contact_id_fkey FOREIGN KEY (contact_id) REFERENCES public.contacts(contact_id);


--
-- Name: leads leads_organization_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.leads
    ADD CONSTRAINT leads_organization_id_fkey FOREIGN KEY (organization_id) REFERENCES public.organizations(organization_id);


--
-- Name: leads leads_stage_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.leads
    ADD CONSTRAINT leads_stage_id_fkey FOREIGN KEY (stage_id) REFERENCES public.pipeline_stages(stage_id);


--
-- PostgreSQL database dump complete
--

\unrestrict CX5HqYbx5fHuOhIKJxvmoggFqHZrG0IxkDAxKdIfwfW5foJGaJ2izy1mzj1z8pD
