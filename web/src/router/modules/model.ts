const Layout = () => import("@/layout/index.vue");

export default {
  path: "/model",
  name: "ModelManagement",
  component: Layout,
  redirect: "/model/index",
  meta: {
    icon: "ep/cpu",
    title: "大模型管理",
    rank: 10
  },
  children: [
    {
      path: "/model/index",
      name: "ModelManagementPage",
      component: () => import("@/views/platform/model/index.vue"),
      meta: {
        title: "大模型管理"
      }
    }
  ]
} satisfies RouteConfigsTable;
